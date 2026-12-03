import re
from datetime import datetime, timedelta, timezone

import pytest

UTC_SECONDS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def create(client, key, **body):
    body.setdefault("url", "https://example.com/a/very/long/path?with=query")
    return client.post("/api/links", json=body, headers=key)


# --- Health and auth ----------------------------------------------------------

def test_health_checks_the_database(client):
    body = client.get("/api/health").json()
    assert body["checks"] == {"db": "ok"}


@pytest.mark.parametrize("headers,status", [
    ({}, 401),
    ({"X-Api-Key": "wtk_not-a-real-key"}, 401),
])
def test_managing_links_needs_a_valid_key(client, headers, status):
    assert client.get("/api/links", headers=headers).status_code == status


def test_read_only_key_cannot_create(client, read_only_key):
    assert create(client, read_only_key).status_code == 403
    assert client.get("/api/links", headers=read_only_key).status_code == 200


# --- Create -------------------------------------------------------------------

def test_create_generates_a_code(client, key):
    response = create(client, key, title="Docs")
    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"_data", "_metadata", "_metaLinks", "_messages"}
    link = body["_data"]["link"]
    assert re.fullmatch(r"[A-Za-z0-9]{7}", link["code"])
    assert link["short_url"] == f"http://testserver/{link['code']}"
    assert link["url"] == "https://example.com/a/very/long/path?with=query"
    assert link["click_count"] == 0
    assert UTC_SECONDS.match(link["created_date"])
    assert link["links"]["linkStats"]["href"] == f"/api/links/{link['id']}/stats"
    assert body["_metadata"]["url"] == {"mandatory": True, "maxLength": 2048}


def test_create_with_custom_code(client, key):
    link = create(client, key, code="launch-2026").json()["_data"]["link"]
    assert link["code"] == "launch-2026"


def test_custom_code_must_be_unique(client, key, other_key):
    create(client, key, code="taken")
    response = create(client, other_key, code="taken")
    assert response.status_code == 409


@pytest.mark.parametrize("body", [
    {"url": "not a url"},
    {"url": "ftp://example.com/file"},
    {"url": "javascript:alert(1)"},
    {"url": "https://example.com", "code": "ab"},           # too short
    {"url": "https://example.com", "code": "has space"},
    {"url": "https://example.com", "code": "api"},          # reserved
    {"url": "https://example.com", "code": "Docs"},         # reserved, any case
    {"url": "http://testserver/abc"},                        # points at itself
    {"url": "https://example.com", "expires_date": "2020-01-01T00:00:00Z"},
])
def test_create_rejects_bad_input(client, key, body):
    assert client.post("/api/links", json=body, headers=key).status_code == 422


def test_short_url_base_can_be_configured(client, key, monkeypatch):
    monkeypatch.setenv("SHORT_URL_BASE", "https://go.example.org/")
    link = create(client, key, code="hello").json()["_data"]["link"]
    assert link["short_url"] == "https://go.example.org/hello"


# --- Redirect -----------------------------------------------------------------

def test_redirect_counts_the_click(client, key):
    link = create(client, key, code="go-now").json()["_data"]["link"]
    response = client.get("/go-now", headers={
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15E148",
        "Referer": "https://news.ycombinator.com/item?id=1",
        "CF-IPCountry": "nz",
    })
    assert response.status_code == 302
    assert response.headers["location"] == link["url"]
    assert response.headers["cache-control"] == "no-store"

    after = client.get(f"/api/links/{link['id']}", headers=key).json()["_data"]["link"]
    assert after["click_count"] == 1
    assert UTC_SECONDS.match(after["last_clicked_date"])


def test_unknown_code_is_404(client):
    assert client.get("/nope123").status_code == 404


def test_expired_link_is_410(client, key, database_path):
    soon = datetime.now(timezone.utc) + timedelta(hours=1)
    link = create(client, key, code="brief", expires_date=soon.isoformat()).json()["_data"]["link"]
    assert UTC_SECONDS.match(link["expires_date"])

    import sqlite3
    with sqlite3.connect(database_path) as conn:
        conn.execute("UPDATE links SET expires_date = '2020-01-01T00:00:00Z' WHERE id = ?", (link["id"],))
    assert client.get("/brief").status_code == 410


def test_docs_are_not_swallowed_by_the_redirect(client):
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200


# --- Read, update, delete -----------------------------------------------------

def test_list_is_per_key_and_paged(client, key, other_key):
    for index in range(3):
        create(client, key, code=f"mine-{index}")
    create(client, other_key, code="theirs")

    first = client.get("/api/links", params={"limit": 2}, headers=key).json()
    # Created in the same second, so the order within the page isn't fixed.
    assert len(first["_data"]["links"]) == 2
    assert first["_metaLinks"]["nextPage"]["href"] == "/api/links?limit=2&offset=2"
    assert first["_metaLinks"]["createLink"] == {"href": "/api/links", "method": "POST"}

    second = client.get("/api/links", params={"limit": 2, "offset": 2}, headers=key).json()
    assert len(second["_data"]["links"]) == 1
    assert "nextPage" not in second["_metaLinks"]

    codes = {link["code"] for page in (first, second) for link in page["_data"]["links"]}
    assert codes == {"mine-0", "mine-1", "mine-2"}


def test_another_keys_link_looks_missing(client, key, other_key):
    link_id = create(client, key).json()["_data"]["link"]["id"]
    assert client.get(f"/api/links/{link_id}", headers=other_key).status_code == 404
    assert client.delete(f"/api/links/{link_id}", headers=other_key).status_code == 404
    assert client.get(f"/api/links/{link_id}", headers=key).status_code == 200


def test_update_changes_the_destination(client, key):
    link = create(client, key, code="moving").json()["_data"]["link"]
    response = client.put(f"/api/links/{link['id']}", json={"url": "https://example.com/new", "title": "New"},
                          headers=key)
    assert response.status_code == 200
    assert response.json()["_data"]["link"]["code"] == "moving"
    assert client.get("/moving").headers["location"] == "https://example.com/new"


def test_delete_is_204_and_removes_the_short_link(client, key):
    link = create(client, key, code="gone").json()["_data"]["link"]
    client.get("/gone")
    response = client.delete(f"/api/links/{link['id']}", headers=key)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/gone").status_code == 404
    assert client.get(f"/api/links/{link['id']}", headers=key).status_code == 404


def test_template(client, key):
    body = client.get("/api/links/template", headers=key).json()
    assert body["_data"]["link"] == {"url": "", "code": None, "title": None, "expires_date": None}
    assert body["_metadata"]["code"] == {"maxLength": 32}


# --- Stats --------------------------------------------------------------------

def test_stats(client, key):
    link = create(client, key, code="stats").json()["_data"]["link"]
    visits = [
        {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "CF-IPCountry": "NZ"},
        {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "CF-IPCountry": "NZ",
         "Referer": "https://www.google.com/search?q=x"},
        {"User-Agent": "Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X)", "CF-IPCountry": "AU"},
        {"User-Agent": "Googlebot/2.1 (+http://www.google.com/bot.html)"},
    ]
    for headers in visits:
        assert client.get("/stats", headers=headers).status_code == 302

    body = client.get(f"/api/links/{link['id']}/stats", params={"days": 7}, headers=key).json()
    stats = body["_data"]["linkStats"]
    assert body["_metadata"] == {}
    assert stats["total_clicks"] == 4
    assert stats["period_clicks"] == 4
    assert len(stats["daily"]) == 7
    assert stats["daily"][-1] == {"date": datetime.now(timezone.utc).date().isoformat(), "clicks": 4}
    assert stats["countries"][0] == {"value": "NZ", "clicks": 2}
    assert {"value": "unknown", "clicks": 1} in stats["countries"]
    assert {"value": "www.google.com", "clicks": 1} in stats["referrers"]
    assert {"value": "direct", "clicks": 3} in stats["referrers"]
    devices = {entry["value"]: entry["clicks"] for entry in stats["devices"]}
    assert devices == {"DESKTOP": 2, "TABLET": 1, "BOT": 1}


# --- QR code ------------------------------------------------------------------

def _decode_png_size(content: bytes) -> tuple[int, int]:
    assert content[:8] == b"\x89PNG\r\n\x1a\n"
    return int.from_bytes(content[16:20], "big"), int.from_bytes(content[20:24], "big")


def test_qr_code_png_by_default(client, key):
    link = create(client, key, code="scan-me").json()["_data"]["link"]
    assert link["links"]["qrCode"]["href"] == f"/api/links/{link['id']}/qr-code"

    response = client.get(link["links"]["qrCode"]["href"], headers=key)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.headers["cache-control"] == "private, max-age=86400"
    assert response.headers["content-disposition"] == 'inline; filename="qr-scan-me.png"'
    width, height = _decode_png_size(response.content)
    assert width == height and width > 0


def test_qr_code_encodes_the_short_url(client, key, monkeypatch):
    import segno
    encoded = []
    real_make = segno.make
    monkeypatch.setattr(segno, "make", lambda text, **kwargs: encoded.append(text) or real_make(text, **kwargs))
    link = create(client, key, code="encoded").json()["_data"]["link"]
    assert client.get(f"/api/links/{link['id']}/qr-code", headers=key).status_code == 200
    # The short URL, not the destination, so scans are counted.
    assert encoded == ["http://testserver/encoded"]


def test_qr_code_svg_scale_and_download(client, key):
    link = create(client, key, code="svg-one").json()["_data"]["link"]
    small = client.get(f"/api/links/{link['id']}/qr-code", params={"scale": 2}, headers=key)
    big = client.get(f"/api/links/{link['id']}/qr-code", params={"scale": 8}, headers=key)
    assert _decode_png_size(big.content)[0] == 4 * _decode_png_size(small.content)[0]

    svg = client.get(f"/api/links/{link['id']}/qr-code", params={"format": "svg", "download": True}, headers=key)
    assert svg.headers["content-type"] == "image/svg+xml"
    assert svg.headers["content-disposition"] == 'attachment; filename="qr-svg-one.svg"'
    assert svg.text.startswith("<svg")


@pytest.mark.parametrize("params", [{"format": "gif"}, {"scale": 0}, {"scale": 41}, {"border": -1}])
def test_qr_code_rejects_bad_options(client, key, params):
    link = create(client, key).json()["_data"]["link"]
    assert client.get(f"/api/links/{link['id']}/qr-code", params=params, headers=key).status_code == 422


def test_qr_code_is_per_key(client, key, other_key, read_only_key):
    link = create(client, key).json()["_data"]["link"]
    assert client.get(f"/api/links/{link['id']}/qr-code").status_code == 401
    assert client.get(f"/api/links/{link['id']}/qr-code", headers=other_key).status_code == 404
    assert client.get("/api/links/nope/qr-code", headers=key).status_code == 404
