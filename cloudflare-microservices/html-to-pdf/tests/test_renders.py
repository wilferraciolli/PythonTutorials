import asyncio
from datetime import timedelta

import pytest
from starlette.requests import HTTPConnection, Request
from wiltech_labs_rest import utc_now

from renders.factory import build_render_service, get_engines

INVOICE_HTML = "<html><body><h1>Invoice #1042</h1><p>Total NZD 230.00</p></body></html>"


def render(client, key, expected=200, **body):
    response = client.post("/api/renders", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response


def file_path(dto) -> str:
    return dto["file_url"].removeprefix("https://render.example.com")


def test_needs_an_api_key(client):
    assert client.post("/api/renders", json={"url": "https://example.com"}).status_code == 401


def test_no_engine_is_503(client, key):
    render(client, key, expected=503, url="https://example.com")


def test_url_to_pdf_with_cloudflare(client, key, engines, cloudflare):
    engines("cloudflare", "gotenberg")
    dto = render(client, key, url="https://example.com/report", page_size="LETTER",
                 landscape=True).json()["_data"]["render"]
    assert dto["content_type"] == "application/pdf" and dto["provider"] == "CLOUDFLARE"
    assert dto["file_url"].startswith("https://render.example.com/renders/") and dto["file_url"].endswith(".pdf")

    sent = cloudflare.requests[0]
    assert sent.url.path == "/client/v4/accounts/acct/browser-rendering/pdf"
    assert sent.headers["authorization"] == "Bearer tok"
    body = cloudflare.json_body()
    assert body["url"] == "https://example.com/report"
    assert body["pdfOptions"] == {"format": "letter", "landscape": True, "printBackground": True}

    stored = client.get(file_path(dto))
    assert stored.status_code == 200 and stored.content.startswith(b"cf:")
    assert stored.headers["content-type"] == "application/pdf"


def test_html_screenshot(client, key, engines, cloudflare):
    engines("cloudflare")
    dto = render(client, key, html=INVOICE_HTML, output="PNG", full_page=False,
                 width=800, height=600).json()["_data"]["render"]
    assert dto["content_type"] == "image/png" and dto["source"] == "html" and dto["file_url"].endswith(".png")
    body = cloudflare.json_body()
    assert cloudflare.requests[0].url.path.endswith("/screenshot")
    assert body["html"] == INVOICE_HTML and body["viewport"] == {"width": 800, "height": 600}
    assert body["screenshotOptions"] == {"fullPage": False, "type": "png"}


def test_gotenberg_form_fields(client, key, engines, gotenberg):
    engines("gotenberg")
    render(client, key, html=INVOICE_HTML)
    sent = gotenberg.requests[0]
    assert sent.url.path == "/forms/chromium/convert/html"
    content = sent.content.decode()
    assert 'filename="index.html"' in content and "Invoice #1042" in content
    assert 'name="paperWidth"\r\n\r\n8.27' in content

    render(client, key, url="https://example.com", output="JPEG")
    assert gotenberg.requests[1].url.path == "/forms/chromium/screenshot/url"


def test_falls_back_when_the_allowance_is_used_up(client, key, engines, cloudflare, gotenberg):
    engines("cloudflare", "gotenberg")
    cloudflare.statuses.append(429)
    assert render(client, key, url="https://example.com").json()["_data"]["render"]["provider"] == "GOTENBERG"


def test_everyone_out_of_allowance_is_429(client, key, engines, cloudflare):
    engines("cloudflare")
    cloudflare.statuses.append(429)
    assert render(client, key, expected=429, url="https://example.com").headers["retry-after"] == "3600"


def test_engine_failure_is_502(client, key, engines, cloudflare, gotenberg):
    engines("cloudflare", "gotenberg")
    cloudflare.statuses.append(500)
    gotenberg.statuses.append(503)
    render(client, key, expected=502, url="https://example.com")


def test_file_delivery_is_not_stored(client, key, engines):
    engines("cloudflare")
    response = render(client, key, url="https://example.com", delivery="FILE")
    assert response.headers["content-type"] == "application/pdf" and response.content.startswith(b"cf:")


def test_expiry_and_cleanup(client, key, engines, database_path):
    engines("cloudflare")
    dto = render(client, key, url="https://example.com", expires_in_hours=1).json()["_data"]["render"]
    service = build_render_service(HTTPConnection({"type": "http", "headers": []}), "https://render.example.com")
    assert asyncio.run(service.run(now=utc_now() + timedelta(hours=2))).removed == 1
    assert client.get(file_path(dto)).status_code == 404


def test_wrong_extension_or_unknown_id_is_404(client, key, engines):
    engines("cloudflare")
    dto = render(client, key, url="https://example.com").json()["_data"]["render"]
    assert client.get(file_path(dto).replace(".pdf", ".png")).status_code == 404
    assert client.get("/renders/not-an-id.pdf").status_code == 404


@pytest.mark.parametrize("body", [
    {},                                                          # neither
    {"url": "https://example.com", "html": "<p>x</p>"},          # both
    {"url": "http://localhost:8080/admin"},
    {"url": "http://192.168.0.1/"},
    {"url": "file:///etc/passwd"},
    {"url": "https://example.com", "output": "GIF"},
    {"url": "https://example.com", "width": 10},
])
def test_validation(client, key, engines, body):
    engines("cloudflare")
    render(client, key, expected=422, **body)


def test_engine_selection(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    assert get_engines(request) == []
    monkeypatch.setenv("CF_ACCOUNT_ID", "a")
    monkeypatch.setenv("CF_BROWSER_API_TOKEN", "t")
    monkeypatch.setenv("GOTENBERG_URL", "http://gotenberg:3000")
    assert [e.name for e in get_engines(request)] == ["CLOUDFLARE", "GOTENBERG"]
    monkeypatch.setenv("RENDER_PROVIDERS", "GOTENBERG")
    assert [e.name for e in get_engines(request)] == ["GOTENBERG"]
