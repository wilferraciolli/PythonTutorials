import json

import httpx
import pytest

from conversions.converters.cloudflare import CloudflareRestConverter

PDF = ("report.pdf", b"%PDF-1.7 fake", "application/pdf")


def upload(client, key, *files, converter=None, expected=200):
    data = {"converter": converter} if converter else None
    response = client.post("/api/conversions", files=[("files", f) for f in files], data=data, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


class FakeCloudflare:
    """Workers AI's /ai/tomarkdown REST endpoint, faked with httpx.MockTransport."""

    def __init__(self, result=None, status=200, success=True):
        self.calls: list[httpx.Request] = []
        self.result, self.status, self.success = result, status, success

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(request)
        if self.status != 200:
            return httpx.Response(self.status, text="boom")
        return httpx.Response(200, json={"success": self.success, "errors": [], "result": self.result})

    def converter(self) -> CloudflareRestConverter:
        return CloudflareRestConverter("acct", "token", httpx.MockTransport(self.handler))


def test_needs_an_api_key(client):
    assert client.post("/api/conversions", files=[("files", ("a.txt", b"x", "text/plain"))]).status_code == 401


def test_text_formats_work_offline(client, key):
    body = upload(client, key,
                  ("notes.txt", b"  Plain notes  ", "text/plain"),
                  ("table.csv", b"a,b\n1,2\n", "text/csv"),
                  ("data.json", b'{"b":1,"a":[1,2]}', "application/json"))
    results = body["_data"]["conversions"]
    assert [r["status"] for r in results] == ["CONVERTED"] * 3
    assert [r["converter"] for r in results] == ["BASIC"] * 3
    assert results[0]["markdown"] == "Plain notes"
    assert results[1]["markdown"].startswith("| a | b |")
    assert results[2]["markdown"].startswith("```json\n{\n")
    assert len(results[0]["sha256"]) == 64 and results[0]["size_bytes"] == 15
    assert body["_messages"] == []
    assert body["_metaLinks"]["formats"] == {"href": "/api/conversions/formats", "method": "GET"}


def test_pdf_without_cloudflare_fails_per_file_not_whole_request(client, key):
    body = upload(client, key, PDF, ("ok.md", b"# Hi", "text/markdown"))
    pdf, md = body["_data"]["conversions"]
    assert pdf["status"] == "FAILED" and "CLOUDFLARE converter" in pdf["error"] and pdf["markdown"] is None
    assert md["status"] == "CONVERTED"
    assert body["_messages"][0]["type"] == "WARNING"


def test_forcing_an_unconfigured_converter_is_503(client, key):
    upload(client, key, PDF, converter="CLOUDFLARE", expected=503)


def test_unknown_type_fails_per_file(client, key):
    result = upload(client, key, ("app.exe", b"MZ", "application/octet-stream"))["_data"]["conversions"][0]
    assert result["status"] == "FAILED" and "Unsupported" in result["error"]


def test_cloudflare_converts_pdf_and_reports_per_file_errors(client, key, with_cloudflare):
    fake = FakeCloudflare(result=[
        {"id": "1", "name": "report.pdf", "mimeType": "application/pdf", "format": "markdown",
         "tokens": 42, "data": "# Report"},
        {"id": "2", "name": "photo.png", "mimeType": "image/png", "format": "error",
         "error": "Some error that prevented this image from being converted"},
    ])
    with_cloudflare(fake.converter())
    body = upload(client, key, PDF, ("photo.png", b"\x89PNG", "image/png"), ("page.html", b"<h1>Hi</h1>", "text/html"))
    pdf, png, html = body["_data"]["conversions"]
    assert (pdf["converter"], pdf["markdown"], pdf["tokens"]) == ("CLOUDFLARE", "# Report", 42)
    assert png["status"] == "FAILED" and "prevented" in png["error"]
    assert (html["converter"], html["markdown"]) == ("BASIC", "# Hi")  # local converter preferred

    request = fake.calls[0]
    assert request.url.path == "/client/v4/accounts/acct/ai/tomarkdown"
    assert request.headers["authorization"] == "Bearer token"
    assert request.content.count(b'name="files"') == 2


def test_same_file_is_served_from_cache(client, key, with_cloudflare):
    fake = FakeCloudflare(result=[{"name": "report.pdf", "format": "markdown", "tokens": 1, "data": "# R"}])
    with_cloudflare(fake.converter())
    upload(client, key, PDF)
    second = upload(client, key, ("renamed.pdf", PDF[1], "application/pdf"))  # same bytes, new name
    assert len(fake.calls) == 1
    result = second["_data"]["conversions"][0]
    assert result["cached"] is True and result["markdown"] == "# R" and result["name"] == "renamed.pdf"
    assert second["_messages"] == [{"type": "INFO", "value": "1 of 1 served from cache."}]


def test_failed_conversions_are_not_cached(client, key, with_cloudflare):
    fake = FakeCloudflare(result=[{"name": "report.pdf", "format": "error", "error": "nope"}])
    with_cloudflare(fake.converter())
    upload(client, key, PDF)
    upload(client, key, PDF)
    assert len(fake.calls) == 2


@pytest.mark.parametrize("fake", [FakeCloudflare(status=500), FakeCloudflare(result=[], success=False)])
def test_cloudflare_failure_is_502(client, key, with_cloudflare, fake):
    with_cloudflare(fake.converter())
    upload(client, key, PDF, expected=502)


def test_limits(client, key, monkeypatch):
    upload(client, key, *[(f"{i}.txt", b"x", "text/plain") for i in range(6)], expected=422)
    from conversions import conversion_router
    monkeypatch.setattr(conversion_router, "MAX_FILE_BYTES", 10)
    upload(client, key, ("big.txt", b"x" * 11, "text/plain"), expected=422)


def test_formats_say_what_is_available(client):
    body = client.get("/api/conversions/formats").json()
    formats = {f["extension"]: f for f in body["_data"]["formats"]}
    assert formats["pdf"]["available"] is False and formats["pdf"]["converters"] == ["CLOUDFLARE"]
    assert formats["html"]["available"] is True and formats["html"]["converters"] == ["BASIC", "CLOUDFLARE"]
    assert "Neuron" in formats["png"]["note"]
    json.dumps(body)


def test_formats_with_cloudflare_rest_configured(client, monkeypatch):
    monkeypatch.setenv("CF_AI_ACCOUNT_ID", "acct")
    monkeypatch.setenv("CF_AI_API_TOKEN", "token")
    formats = {f["extension"]: f for f in client.get("/api/conversions/formats").json()["_data"]["formats"]}
    assert formats["pdf"]["available"] is True
