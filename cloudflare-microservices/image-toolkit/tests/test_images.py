import base64
import hashlib
import hmac
import struct

import pytest

from conftest import jpeg_with_exif, png
from images.engines import ImgproxyEngine, Transform
from images.inspect import inspect, strip_jpeg_metadata


def upload(client, key, data, name="photo.jpg", expected=201, **form):
    response = client.post("/api/images", files={"file": (name, data, "application/octet-stream")},
                           data=form or None, headers=key)
    assert response.status_code == expected, response.text
    return response.json()["_data"]["image"] if expected == 201 else response.json()


def path(url: str) -> str:
    return url.removeprefix("https://img.example.com")


def test_needs_an_api_key_to_upload(client):
    assert client.post("/api/images", files={"file": ("a.png", png(1, 1), "image/png")}).status_code == 401


def test_jpeg_upload_strips_exif_and_reads_size(client, key):
    original = jpeg_with_exif(1600, 900)
    image = upload(client, key, original)
    assert (image["format"], image["width"], image["height"]) == ("jpeg", 1600, 900)
    assert image["metadata_stripped"] is True and image["size_bytes"] < len(original)
    stored = client.get(path(image["original_url"]))
    assert stored.status_code == 200 and stored.headers["content-type"] == "image/jpeg"
    assert b"GPS" not in stored.content and b"secret comment" not in stored.content
    assert stored.content.endswith(b"PIXELDATA\xff\xd9") and b"JFIF" in stored.content
    assert "immutable" in stored.headers["cache-control"]


def test_stripping_can_be_turned_off(client, key):
    image = upload(client, key, jpeg_with_exif(10, 10), strip_metadata="false")
    assert image["metadata_stripped"] is False
    assert b"GPS" in client.get(path(image["original_url"])).content


def test_variant_is_made_once_through_imgproxy(client, key, imgproxy):
    image = upload(client, key, png(800, 600), name="logo.png")
    first = client.get(path(image["original_url"]).replace("/original", "") + "?w=400&h=300&fit=cover&format=webp&q=70")
    assert first.status_code == 200 and first.headers["content-type"] == "image/webp"
    assert len(imgproxy.requests) == 1
    again = client.get(path(image["original_url"]).replace("/original", "") + "?w=400&h=300&fit=cover&format=webp&q=70")
    assert again.content == first.content and len(imgproxy.requests) == 1
    detail = client.get(f"/api/images/{image['id']}", headers=key).json()["_data"]["image"]
    assert detail["variants"] == ["w400-h300-cover-q70.webp"]


def test_no_parameters_serves_the_original(client, key, imgproxy):
    image = upload(client, key, png(5, 5), name="a.png")
    response = client.get(f"/images/{image['id']}")
    assert response.content == png(5, 5) and imgproxy.requests == []


def test_keep_format_after_resize(client, key, imgproxy):
    image = upload(client, key, png(50, 50), name="a.png")
    response = client.get(f"/images/{image['id']}?w=10")
    assert response.headers["content-type"] == "image/png"
    assert imgproxy.requests[0].url.path.endswith(".png")


def test_imgproxy_signed_url():
    engine = ImgproxyEngine("https://imgproxy", "https://img.example.com", "0a0b", "0c0d")
    signed = engine.path_for("abc", Transform(400, 0, "cover", "webp", 80))
    source = base64.urlsafe_b64encode(b"https://img.example.com/images/abc/original").decode().rstrip("=")
    unsigned = f"/rs:fill:400:0:1/q:80/{source}.webp"
    expected = base64.urlsafe_b64encode(
        hmac.new(bytes.fromhex("0a0b"), bytes.fromhex("0c0d") + unsigned.encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    assert signed == f"/{expected}{unsigned}"
    assert ImgproxyEngine("https://i", "https://s", None, None).path_for("x", Transform(1, 1, "contain", "png", 50)) \
        .startswith("/insecure/rs:fit:1:1:1/q:50/")


def test_variant_limit_and_errors(client, key, imgproxy, options, monkeypatch):
    image = upload(client, key, png(100, 100), name="a.png")
    from images import image_service
    monkeypatch.setattr(image_service, "MAX_VARIANTS_PER_IMAGE", 1)
    assert client.get(f"/images/{image['id']}?w=10").status_code == 200
    assert client.get(f"/images/{image['id']}?w=20").status_code == 429
    assert client.get(f"/images/{image['id']}?w=10").status_code == 200   # existing ones still served

    imgproxy.status = 500
    second = upload(client, key, png(100, 100), name="b.png")
    assert client.get(f"/images/{second['id']}?w=30").status_code == 502
    options["engines"] = False
    assert client.get(f"/images/{second['id']}?w=40").status_code == 503


def test_delete_removes_original_and_variants(client, key, other_key):
    image = upload(client, key, png(100, 100), name="a.png")
    client.get(f"/images/{image['id']}?w=10")
    assert client.delete(f"/api/images/{image['id']}", headers=other_key).status_code == 404
    assert client.delete(f"/api/images/{image['id']}", headers=key).status_code == 204
    assert client.get(f"/images/{image['id']}/original").status_code == 404
    assert client.get(f"/images/{image['id']}?w=10").status_code == 404


@pytest.mark.parametrize("query", ["w=0", "w=5000", "fit=stretch", "format=bmp", "q=0"])
def test_variant_validation(client, key, query):
    image = upload(client, key, png(10, 10), name="a.png")
    assert client.get(f"/images/{image['id']}?{query}").status_code == 422


def test_not_an_image(client, key):
    upload(client, key, b"%PDF-1.7", name="doc.pdf", expected=422)


def test_inspect_formats():
    assert inspect(png(640, 480)).width == 640
    gif = b"GIF89a" + struct.pack("<HH", 32, 16) + b"\x00" * 10
    assert (inspect(gif).format, inspect(gif).width, inspect(gif).height) == ("gif", 32, 16)
    webp = b"RIFF\x00\x00\x00\x00WEBPVP8X" + b"\x00" * 8 + (1919).to_bytes(3, "little") + (1079).to_bytes(3, "little")
    assert (inspect(webp).width, inspect(webp).height) == (1920, 1080)
    assert inspect(b"hello") is None
    assert strip_jpeg_metadata(b"not a jpeg") == b"not a jpeg"
