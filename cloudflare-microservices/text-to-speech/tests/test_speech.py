import json

import pytest
from starlette.requests import Request

from speech.speech_router import get_engines


def speak(client, key, expected=200, **body):
    response = client.post("/api/speech", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response


def test_needs_an_api_key(client):
    assert client.post("/api/speech", json={"text": "hi"}).status_code == 401


def test_no_engine_is_503(client, key):
    speak(client, key, expected=503, text="Hello")


def test_aura_english_link_and_public_audio(client, key, engines, aura):
    engines("aura", "piper")
    speech = speak(client, key, text="Hello   world", voice="Orion").json()["_data"]["speech"]
    assert speech["provider"] == "CLOUDFLARE" and speech["model"] == "@cf/deepgram/aura-2-en"
    assert speech["characters"] == 11 and speech["cached"] is False
    assert speech["audio_url"].startswith("https://tts.example.com/audio/") and speech["audio_url"].endswith(".mp3")

    sent = aura.requests[0]
    assert sent.url.path == "/client/v4/accounts/acct/ai/run/@cf/deepgram/aura-2-en"
    assert json.loads(sent.content) == {"text": "Hello world", "speaker": "orion", "encoding": "mp3"}

    audio = client.get(speech["audio_url"].removeprefix("https://tts.example.com"))
    assert audio.status_code == 200 and audio.content == b"ID3aura:Hello world"
    assert audio.headers["content-type"] == "audio/mpeg" and "immutable" in audio.headers["cache-control"]


def test_spanish_uses_aura_es(client, key, engines, aura):
    engines("aura")
    speech = speak(client, key, text="Hola", language="es").json()["_data"]["speech"]
    assert speech["model"] == "@cf/deepgram/aura-2-es"
    assert json.loads(aura.requests[0].content)["speaker"] == "aquila"


def test_other_languages_go_to_the_openai_compatible_engine(client, key, engines, aura, piper):
    engines("aura", "piper")
    speech = speak(client, key, text="Olá mundo", language="pt", voice="pt_BR-faber").json()["_data"]["speech"]
    assert speech["provider"] == "OPENAI" and aura.requests == []
    assert json.loads(piper.requests[0].content) == {"model": "piper", "input": "Olá mundo",
                                                     "voice": "pt_BR-faber", "response_format": "mp3"}


def test_language_nobody_speaks_is_422(client, key, engines):
    engines("aura")
    assert "Piper" in speak(client, key, expected=422, text="Olá", language="pt").json()["detail"]


def test_unknown_aura_voice_is_422(client, key, engines):
    engines("aura")
    speak(client, key, expected=422, text="Hi", voice="hal9000")


def test_audio_delivery(client, key, engines):
    engines("piper")
    response = speak(client, key, text="Direct", delivery="AUDIO")
    assert response.headers["content-type"] == "audio/mpeg" and response.content == b"ID3piper:Direct"


def test_cache_by_content(client, key, engines, aura):
    engines("aura")
    first = speak(client, key, text="Same text").json()["_data"]["speech"]
    second = speak(client, key, text="Same   text").json()
    assert len(aura.requests) == 1
    assert second["_data"]["speech"]["cached"] is True and second["_data"]["speech"]["audio_url"] == first["audio_url"]
    speak(client, key, text="Same text", voice="zeus")
    assert len(aura.requests) == 2  # another voice is another recording


def test_fallback_and_errors(client, key, engines, aura, piper):
    engines("aura", "piper")
    aura.statuses.append(500)
    body = speak(client, key, text="Fallback please").json()
    assert body["_data"]["speech"]["provider"] == "OPENAI" and "CLOUDFLARE" in body["_messages"][0]["value"]

    aura.statuses.append(429)
    piper.statuses.append(429)
    assert speak(client, key, expected=429, text="Both busy").headers["retry-after"] == "60"


def test_unknown_audio_is_404(client, engines):
    engines("aura")
    assert client.get("/audio/" + "a" * 64 + ".mp3").status_code == 404
    assert client.get("/audio/nothex.mp3").status_code == 404


@pytest.mark.parametrize("body", [{"text": ""}, {"text": "x" * 2001}, {"text": "x", "language": "english"},
                                  {"text": "x", "provider": "POLLY"}])
def test_validation(client, key, engines, body):
    engines("aura")
    speak(client, key, expected=422, **body)


def test_engine_selection(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    assert get_engines(request) == []
    monkeypatch.setenv("CF_AI_ACCOUNT_ID", "a")
    monkeypatch.setenv("CF_AI_API_TOKEN", "t")
    monkeypatch.setenv("TTS_OPENAI_BASE_URL", "http://piper:8000/v1")
    assert [e.name for e in get_engines(request)] == ["CLOUDFLARE", "OPENAI"]
    monkeypatch.setenv("TTS_PROVIDERS", "OPENAI")
    assert [e.name for e in get_engines(request)] == ["OPENAI"]
