import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "API is running"


def test_qr_code_svg_is_the_default():
    response = client.get("/api/qr-codes", params={"data": "https://example.com"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.content.startswith(b"<svg")
    assert "immutable" in response.headers["cache-control"]
    assert response.headers["content-disposition"] == 'inline; filename="qr-code.svg"'


def test_qr_code_png_with_colours_and_download():
    response = client.get("/api/qr-codes", params={
        "data": "hello", "format": "png", "scale": 5, "dark": "1a2b3c", "light": "fafafa", "download": True,
    })
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(PNG_SIGNATURE)
    assert response.headers["content-disposition"] == 'attachment; filename="qr-code.png"'


def test_qr_code_round_trips_when_decoded():
    # Optional and heavy, so not a dev dependency:
    #   uv run --with opencv-python-headless pytest
    cv2 = pytest.importorskip("cv2")
    numpy = pytest.importorskip("numpy")
    response = client.get("/api/qr-codes", params={"data": "round trip", "format": "png"})
    image = cv2.imdecode(numpy.frombuffer(response.content, numpy.uint8), cv2.IMREAD_GRAYSCALE)
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
    assert text == "round trip"


@pytest.mark.parametrize("params", [
    {},                                          # data is required
    {"data": ""},                                # and not empty
    {"data": "x", "dark": "#000000"},            # colours are 6 hex digits, no '#'
    {"data": "x", "scale": 0},
    {"data": "x", "format": "gif"},
    {"data": "x", "error": "Z"},
])
def test_qr_code_rejects_bad_input(params):
    assert client.get("/api/qr-codes", params=params).status_code == 422


def test_qr_code_too_much_data_is_a_clear_422():
    response = client.get("/api/qr-codes", params={"data": "x" * 2900, "error": "H"})
    assert response.status_code == 422
    assert "Too much data" in response.json()["detail"]


def test_wifi_qr_code():
    response = client.get("/api/qr-codes/wifi", params={"ssid": "Home", "password": "secret123"})
    assert response.status_code == 200
    assert response.headers["content-disposition"] == 'inline; filename="wifi.svg"'


def test_open_wifi_needs_no_password():
    response = client.get("/api/qr-codes/wifi", params={"ssid": "Cafe", "security": "NONE"})
    assert response.status_code == 200


@pytest.mark.parametrize("params", [
    {"ssid": "Home"},                                            # WPA without a password
    {"ssid": "Cafe", "security": "NONE", "password": "secret"},  # open network with one
])
def test_wifi_password_must_match_security(params):
    assert client.get("/api/qr-codes/wifi", params=params).status_code == 422


def test_vcard_qr_code():
    response = client.get("/api/qr-codes/vcard", params={
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com", "phone": "", "format": "png",
    })
    assert response.status_code == 200
    assert response.content.startswith(PNG_SIGNATURE)


def test_qr_code_template_uses_the_envelope():
    body = client.get("/api/qr-codes/template").json()
    assert set(body) == {"_data", "_metadata", "_metaLinks", "_messages"}
    assert body["_data"]["qrCode"]["data"] == ""
    assert body["_data"]["qrCode"]["format"] == "svg"
    assert body["_metadata"]["data"] == {"mandatory": True, "maxLength": 2953}
    assert [value["id"] for value in body["_metadata"]["error"]["values"]] == ["L", "M", "Q", "H"]
    assert body["_metaLinks"]["wifiQrCode"] == {"href": "/api/qr-codes/wifi", "method": "GET"}
    assert body["_messages"] == []


@pytest.mark.parametrize("barcode_type,data", [
    ("code128", "ASSET-00042"),
    ("ean13", "590123412345"),
    ("upca", "03600029145"),
    ("isbn13", "978-3-16-148410-0"),
])
def test_barcode_svg(barcode_type, data):
    response = client.get("/api/barcodes", params={"data": data, "type": barcode_type})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"
    assert b"<svg" in response.content


@pytest.mark.parametrize("params", [
    {"data": "ABC", "type": "ean13"},       # digits only
    {"data": "123", "type": "ean13"},       # wrong number of digits
    {"data": "x", "type": "qr"},            # not a barcode type
])
def test_barcode_rejects_bad_input(params):
    assert client.get("/api/barcodes", params=params).status_code == 422


def test_barcode_template():
    body = client.get("/api/barcodes/template").json()
    assert body["_data"]["barcode"]["type"] == "code128"
    assert "ean13" in [value["id"] for value in body["_metadata"]["type"]["values"]]
    assert body["_metaLinks"]["barcode"] == {"href": "/api/barcodes", "method": "GET"}
