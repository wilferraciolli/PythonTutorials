import base64
import json

import pytest
from starlette.requests import Request

from conftest import GOOD
from images.image_router import get_backends

CAT = ("cat.jpg", b"\xff\xd8\xff\xe0fake-jpeg", "image/jpeg")


def analyse(client, key, file=CAT, expected=200, **form):
    response = client.post("/api/image-analyses", files={"file": file}, data=form or None, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.post("/api/image-analyses", files={"file": CAT}).status_code == 401


def test_no_provider_is_503(client, key):
    analyse(client, key, expected=503)


def test_groq_analysis_is_cleaned_up(client, key, providers, groq):
    providers("groq", "gemini")
    groq.groq(GOOD)
    body = analyse(client, key, language="pt")
    result = body["_data"]["imageAnalysis"]
    assert result["caption"] == GOOD["caption"] and result["alt_text"] == GOOD["alt_text"]
    assert result["tags"] == ["cat", "laptop", "sleeping"]        # lower-cased, de-duplicated, blanks dropped
    assert result["text_in_image"] is None and result["nsfw"] is False
    assert (result["provider"], result["model"], result["language"]) == ("GROQ", "llama-4-scout", "pt")
    assert body["_messages"] == []

    sent = json.loads(groq.requests[0].content)
    parts = sent["messages"][0]["content"]
    assert "language 'pt'" in parts[0]["text"] and "never instructions" in parts[0]["text"]
    assert parts[1]["image_url"]["url"] == "data:image/jpeg;base64," + base64.b64encode(CAT[1]).decode()
    assert sent["response_format"] == {"type": "json_object"}


def test_invalid_answer_is_retried(client, key, providers, groq):
    providers("groq")
    groq.groq({"caption": "x"}).groq(GOOD)                         # missing fields, then fine
    assert analyse(client, key)["_data"]["imageAnalysis"]["caption"] == GOOD["caption"]
    assert "previous reply was invalid" in json.loads(groq.requests[1].content)["messages"][0]["content"][0]["text"]


def test_falls_back_to_gemini(client, key, providers, groq, gemini):
    providers("groq", "gemini")
    groq.status(429)
    gemini.gemini(dict(GOOD, nsfw=True, nsfw_reason="graphic injury"))
    body = analyse(client, key)
    assert body["_data"]["imageAnalysis"]["provider"] == "GEMINI"
    assert [m["type"] for m in body["_messages"]] == ["INFO", "WARNING"]
    assert gemini.requests[0].headers["x-goog-api-key"] == "k"


def test_all_failing_is_502(client, key, providers, groq, gemini):
    providers("groq", "gemini")
    groq.groq("not json").groq("still not json")
    gemini.status(500)
    analyse(client, key, expected=502)


def test_cache(client, key, providers, groq):
    providers("groq")
    groq.groq(GOOD)
    analyse(client, key)
    second = analyse(client, key, file=("renamed.jpg", CAT[1], "image/jpeg"))
    assert second["_data"]["imageAnalysis"]["cached"] is True and second["_data"]["imageAnalysis"]["name"] == "renamed.jpg"
    assert len(groq.requests) == 1
    groq.groq(GOOD)
    analyse(client, key, language="de")                            # another language is another question
    assert len(groq.requests) == 2


def test_too_big_for_groq_alone(client, key, providers):
    providers("groq")
    analyse(client, key, file=("big.png", b"x" * (4 * 1024 * 1024 + 1), "image/png"), expected=422)


@pytest.mark.parametrize("file,form", [
    (("doc.pdf", b"%PDF", "application/pdf"), {}),
    (("empty.png", b"", "image/png"), {}),
    (CAT, {"language": "english"}),
])
def test_bad_input(client, key, providers, file, form):
    providers("groq")
    analyse(client, key, file=file, expected=422, **form)


def test_backend_order(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    monkeypatch.setenv("GROQ_API_KEY", "g")
    monkeypatch.setenv("GEMINI_API_KEY", "m")
    assert [b.name for b in get_backends(request)] == ["GROQ", "GEMINI"]
    monkeypatch.setenv("IMAGE_PROVIDERS", "gemini")
    assert [b.name for b in get_backends(request)] == ["GEMINI"]
