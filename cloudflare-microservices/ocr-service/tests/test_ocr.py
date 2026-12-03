import base64
import json

import pytest
from starlette.requests import Request

from conftest import gemini_reply, groq_reply, ocrspace_reply
from ocr.enums import OcrProvider
from ocr.providers.factory import get_ocr_backends

PNG = ("receipt.png", b"\x89PNG\r\n\x1a\nfake-image", "image/png")
PDF = ("scan.pdf", b"%PDF-1.7 fake", "application/pdf")


def ocr(client, key, file, expected=200, **form):
    response = client.post("/api/ocr", files={"file": file}, data=form or None, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.post("/api/ocr", files={"file": PNG}).status_code == 401


def test_no_provider_configured_is_503(client, key):
    assert "No OCR provider" in ocr(client, key, PNG, expected=503)["detail"]


def test_image_through_groq_vision(client, key, backends, groq):
    backends("groq", "gemini")
    groq.reply(body=groq_reply("ACME Ltd\nTotal 230.00\n"))
    body = ocr(client, key, PNG, language="en")
    result = body["_data"]["ocrResult"]
    assert result["provider"] == "GROQ" and result["model"] == "llama-4-scout"
    assert result["pages"] == [{"page": 1, "text": "ACME Ltd\nTotal 230.00"}]
    assert result["full_text"] == "ACME Ltd\nTotal 230.00"
    assert result["mime_type"] == "image/png" and len(result["id"]) == 36
    assert body["_messages"] == []

    sent = json.loads(groq.requests[0].content)
    image = sent["messages"][0]["content"][1]["image_url"]["url"]
    assert image == "data:image/png;base64," + base64.b64encode(PNG[1]).decode()
    assert "'en'" in sent["messages"][0]["content"][0]["text"]


def test_pdf_skips_groq_and_uses_gemini_pages(client, key, backends, groq, gemini):
    backends("groq", "gemini")
    gemini.reply(body=gemini_reply(["Page one", "Page two"]))
    result = ocr(client, key, PDF)["_data"]["ocrResult"]
    assert result["provider"] == "GEMINI"
    assert [p["page"] for p in result["pages"]] == [1, 2]
    assert result["full_text"] == "Page one\n\nPage two"
    assert groq.requests == []  # Groq can't read PDFs, so it wasn't asked
    sent = json.loads(gemini.requests[0].content)
    assert sent["contents"][0]["parts"][0]["inline_data"]["mime_type"] == "application/pdf"
    assert gemini.requests[0].headers["x-goog-api-key"] == "k"


def test_falls_back_when_rate_limited(client, key, backends, groq, gemini, ocrspace):
    backends("gemini", "ocrspace")
    gemini.reply(429, {"error": {"status": "RESOURCE_EXHAUSTED"}})
    ocrspace.reply(body=ocrspace_reply(["Hello"]))
    body = ocr(client, key, PNG)
    assert body["_data"]["ocrResult"]["provider"] == "OCRSPACE"
    assert body["_messages"][0]["value"] == "Read by OCRSPACE; GEMINI failed or was rate-limited."
    assert ocrspace.requests[0].headers["apikey"] == "k"


def test_everyone_rate_limited_is_429_with_retry_after(client, key, backends, gemini, ocrspace):
    backends("gemini", "ocrspace")
    gemini.reply(429, {}, {"retry-after": "30"})
    ocrspace.reply(429, {})
    response = client.post("/api/ocr", files={"file": PNG}, headers=key)
    assert response.status_code == 429
    assert response.headers["retry-after"] == "30"


def test_everyone_failing_is_502(client, key, backends, gemini, ocrspace):
    backends("gemini", "ocrspace")
    gemini.reply(500, {})
    ocrspace.reply(body={"IsErroredOnProcessing": True, "ErrorMessage": ["E301"]})
    ocr(client, key, PNG, expected=502)


def test_gemini_bad_answer_falls_through(client, key, backends, gemini, ocrspace):
    backends("gemini", "ocrspace")
    gemini.reply(body={"candidates": [{"content": {"parts": [{"text": "not json"}]}}]})
    ocrspace.reply(body=ocrspace_reply(["ok"]))
    assert ocr(client, key, PNG)["_data"]["ocrResult"]["provider"] == "OCRSPACE"


def test_file_nobody_can_read_is_422(client, key, backends):
    backends("groq")
    assert "PDFs need GEMINI or OCRSPACE" in ocr(client, key, PDF, expected=422)["detail"]


def test_forcing_a_provider(client, key, backends, groq, gemini):
    backends("groq", "gemini")
    gemini.reply(body=gemini_reply(["forced"]))
    assert ocr(client, key, PNG, provider="GEMINI")["_data"]["ocrResult"]["provider"] == "GEMINI"
    assert groq.requests == []
    ocr(client, key, PNG, provider="OCRSPACE", expected=503)


def test_cache_by_file_hash(client, key, backends, groq):
    backends("groq")
    groq.reply(body=groq_reply("cached text"))
    first = ocr(client, key, PNG)["_data"]["ocrResult"]
    second = ocr(client, key, ("other-name.png", PNG[1], "image/png"))
    assert len(groq.requests) == 1
    assert second["_data"]["ocrResult"]["id"] == first["id"]
    assert second["_data"]["ocrResult"]["cached"] is True
    assert second["_messages"] == [{"type": "INFO", "value": "Served from cache."}]


def test_blank_page_warns(client, key, backends, groq):
    backends("groq")
    groq.reply(body=groq_reply("   "))
    body = ocr(client, key, PNG)
    assert body["_messages"] == [{"type": "WARNING", "value": "No text was found in the file."}]


@pytest.mark.parametrize("form", [{"language": "english"}, {"provider": "TESSERACT"}])
def test_bad_form_values(client, key, backends, form):
    backends("groq")
    ocr(client, key, PNG, expected=422, **form)


def test_empty_file(client, key, backends):
    backends("groq")
    ocr(client, key, ("a.png", b"", "image/png"), expected=422)


def test_factory_reads_keys_and_order(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    assert get_ocr_backends(request) == []
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("OCRSPACE_API_KEY", "o")
    assert [b.provider for b in get_ocr_backends(request)] == [OcrProvider.GEMINI, OcrProvider.OCRSPACE]
    monkeypatch.setenv("OCR_PROVIDERS", "ocrspace, gemini")
    assert [b.provider for b in get_ocr_backends(request)] == [OcrProvider.OCRSPACE, OcrProvider.GEMINI]
