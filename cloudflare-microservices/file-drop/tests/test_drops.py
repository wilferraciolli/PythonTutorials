import asyncio
import hashlib
import sqlite3
from datetime import timedelta

import pytest
from wiltech_labs_rest import utc_now

from drops.drop_service import safe_filename
from drops.factory import build_drop_service
from drops.passwords import check_password, hash_password
from starlette.requests import HTTPConnection

PDF = b"%PDF-1.7 a small report"


def create(client, key, expected=201, files=None, **form):
    response = client.post("/api/drops", data=form, files=files, headers=key)
    assert response.status_code == expected, response.text
    return response.json()["_data"]["drop"] if expected == 201 else response.json()


def share_path(drop) -> str:
    return drop["share_url"].removeprefix("http://testserver")


def test_needs_an_api_key_to_create(client):
    assert client.post("/api/drops", data={"text": "x"}).status_code == 401


def test_file_drop_round_trip(client, key, files_dir):
    drop = create(client, key, files={"file": ("Q3 report.pdf", PDF, "application/pdf")}, expires_in_hours="48")
    assert drop["kind"] == "FILE" and drop["filename"] == "Q3 report.pdf" and drop["size_bytes"] == len(PDF)
    assert drop["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert drop["share_url"].startswith("http://testserver/d/") and drop["password_protected"] is False
    assert (files_dir / "drops" / drop["id"]).read_bytes() == PDF

    response = client.get(share_path(drop))
    assert response.status_code == 200 and response.content == PDF
    assert response.headers["content-disposition"] == 'attachment; filename="Q3 report.pdf"'
    assert response.headers["content-security-policy"] == "sandbox"
    assert response.headers["cache-control"] == "no-store"


def test_text_paste(client, key):
    drop = create(client, key, text="print('hello')\n")
    response = client.get(share_path(drop))
    assert response.text == "print('hello')\n" and response.headers["content-type"].startswith("text/plain")
    assert response.headers["content-disposition"] == 'inline; filename="paste.txt"'


def test_info_does_not_use_up_a_burn_after_reading_drop(client, key, files_dir):
    drop = create(client, key, text="one-time secret", burn_after_reading="true")
    assert drop["max_downloads"] == 1
    info = client.get(share_path(drop) + "/info").json()["_data"]["dropInfo"]
    assert info["burn_after_reading"] is True and info["downloads_left"] == 1
    assert client.get(share_path(drop)).text == "one-time secret"
    assert client.get(share_path(drop)).status_code in (404, 410)   # gone after one read
    assert not (files_dir / "drops" / drop["id"]).exists()


def test_password(client, key):
    drop = create(client, key, text="private", password="hunter22")
    assert drop["password_protected"] is True
    assert client.get(share_path(drop)).status_code == 401
    assert client.get(share_path(drop), headers={"X-Drop-Password": "wrong"}).status_code == 401
    assert client.get(share_path(drop), headers={"X-Drop-Password": "hunter22"}).text == "private"
    assert client.post(share_path(drop), data={"password": "hunter22"}).text == "private"


def test_max_downloads(client, key):
    drop = create(client, key, text="twice", max_downloads="2")
    assert client.get(share_path(drop)).status_code == 200
    assert client.get(share_path(drop)).status_code == 200
    assert client.get(share_path(drop)).status_code == 410
    assert client.get(share_path(drop) + "/info").status_code == 410


def test_expired_drop_is_gone_and_cleaned_up(client, key, database_path, files_dir):
    drop = create(client, key, text="old news")
    with sqlite3.connect(database_path) as conn:
        conn.execute("UPDATE drops SET expires_date = '2020-01-01T00:00:00Z' WHERE id = ?", (drop["id"],))
    assert client.get(share_path(drop)).status_code == 410
    assert client.post("/api/drops/runs", headers=key).json()["_data"]["run"]["removed"] == 1
    assert client.get(share_path(drop)).status_code == 404
    assert not (files_dir / "drops" / drop["id"]).exists()


def test_cleanup_with_a_future_clock(database_path, key, client):
    create(client, key, text="soon gone", expires_in_hours="1")
    service = build_drop_service(HTTPConnection({"type": "http", "headers": []}), "http://x")
    assert asyncio.run(service.run(now=utc_now() + timedelta(hours=2))).removed == 1


def test_owner_list_and_delete(client, key, other_key):
    drop = create(client, key, text="mine")
    assert [d["id"] for d in client.get("/api/drops", headers=key).json()["_data"]["drops"]] == [drop["id"]]
    assert client.get("/api/drops", headers=other_key).json()["_data"]["drops"] == []
    assert client.delete(f"/api/drops/{drop['id']}", headers=other_key).status_code == 404
    assert client.delete(f"/api/drops/{drop['id']}", headers=key).status_code == 204
    assert client.get(share_path(drop)).status_code == 404


@pytest.mark.parametrize("form,files", [
    ({}, None),                                                              # nothing
    ({"text": "x"}, {"file": ("a.txt", b"x", "text/plain")}),                 # both
    ({"text": "   "}, None),
    ({"text": "x", "expires_in_hours": "0"}, None),
    ({"text": "x", "password": "abc"}, None),                                 # too short
])
def test_validation(client, key, form, files):
    create(client, key, expected=422, files=files, **form)


def test_unknown_link(client):
    assert client.get("/d/not-a-token").status_code == 404


def test_units():
    assert safe_filename('../../etc/"passwd"\r\n', "file") == "passwd"
    assert safe_filename(None, "paste.txt") == "paste.txt"
    stored = hash_password("s3cret", 1000)
    assert check_password("s3cret", stored) and not check_password("nope", stored)
    assert not check_password("s3cret", "md5$x")
