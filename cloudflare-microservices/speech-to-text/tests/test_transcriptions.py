import base64
import json

import pytest
from starlette.requests import Request

from conftest import GROQ_VERBOSE, WORKERS_AI
from transcriptions.enums import SttProvider
from transcriptions.providers.base import Segment
from transcriptions.providers.factory import get_transcribers
from transcriptions.subtitles import to_srt, to_vtt

MEMO = ("memo.m4a", b"fake-m4a-audio", "audio/mp4")


def transcribe(client, key, file=MEMO, expected=200, **form):
    response = client.post("/api/transcriptions", files={"file": file}, data=form or None, headers=key)
    assert response.status_code == expected, response.text
    return response


def test_needs_an_api_key(client):
    assert client.post("/api/transcriptions", files={"file": MEMO}).status_code == 401


def test_no_provider_is_503(client, key):
    transcribe(client, key, expected=503)


def test_groq_transcript_with_segments_and_vtt(client, key, providers, groq):
    providers("groq", "cloudflare")
    groq.add(200, GROQ_VERBOSE)
    body = transcribe(client, key, language="en").json()
    result = body["_data"]["transcription"]
    assert result["provider"] == "GROQ" and result["model"] == "whisper-large-v3-turbo"
    assert result["text"] == "Hello there. General Kenobi."
    assert result["segments"][1] == {"start": 1.6, "end": 3.2, "text": "General Kenobi."}
    assert result["vtt"].startswith("WEBVTT\n\n00:00:00.000 --> 00:00:01.400\nHello there.")
    assert result["language"] == "english" and result["duration"] == 3.2

    sent = groq.requests[0]
    assert sent.url.path == "/openai/v1/audio/transcriptions"
    assert b'name="response_format"\r\n\r\nverbose_json' in sent.content
    assert b'name="language"\r\n\r\nen' in sent.content


def test_falls_back_to_workers_ai(client, key, providers, groq, workers_ai):
    providers("groq", "cloudflare")
    groq.add(429, {"error": {"message": "audio seconds per hour"}}, {"retry-after": "12"})
    workers_ai.add(200, WORKERS_AI)
    body = transcribe(client, key).json()
    assert body["_data"]["transcription"]["provider"] == "CLOUDFLARE"
    assert body["_messages"][0]["value"].startswith("Transcribed by CLOUDFLARE; GROQ")
    sent = json.loads(workers_ai.requests[0].content)
    assert base64.b64decode(sent["audio"]) == MEMO[1]
    assert workers_ai.requests[0].url.path.endswith("/ai/run/@cf/openai/whisper-large-v3-turbo")


def test_all_rate_limited_is_429(client, key, providers, groq):
    providers("groq")
    groq.add(429, {}, {"retry-after": "12"})
    response = transcribe(client, key, expected=429)
    assert response.headers["retry-after"] == "12"


def test_all_failing_is_502(client, key, providers, groq, workers_ai):
    providers("groq", "cloudflare")
    groq.add(500, {})
    workers_ai.add(200, {"success": False, "errors": [{"message": "bad audio"}]})
    transcribe(client, key, expected=502)


@pytest.mark.parametrize("fmt,media,start", [
    ("vtt", "text/vtt", "WEBVTT"),
    ("srt", "application/x-subrip", "1\n00:00:00,000 --> 00:00:01,400\nHello there."),
    ("txt", "text/plain", "Hello there. General Kenobi."),
])
def test_subtitle_formats(client, key, providers, groq, fmt, media, start):
    providers("groq")
    groq.add(200, GROQ_VERBOSE)
    response = transcribe(client, key, format=fmt)
    assert response.headers["content-type"].startswith(media)
    assert response.text.startswith(start)


def test_cache(client, key, providers, groq):
    providers("groq")
    groq.add(200, GROQ_VERBOSE)
    first = transcribe(client, key).json()["_data"]["transcription"]
    second = transcribe(client, key, file=("again.m4a", MEMO[1], "audio/mp4")).json()
    assert len(groq.requests) == 1
    assert second["_data"]["transcription"]["id"] == first["id"]
    assert second["_data"]["transcription"]["name"] == "again.m4a"
    assert second["_messages"] == [{"type": "INFO", "value": "Served from cache."}]


def test_too_big_for_every_provider(client, key, providers, monkeypatch):
    providers("cloudflare")
    from transcriptions.providers import workers_ai_whisper
    monkeypatch.setattr(workers_ai_whisper.WorkersAiWhisper, "max_bytes", 5)
    assert "too large" in transcribe(client, key, expected=422).json()["detail"]


@pytest.mark.parametrize("file,form", [
    (("notes.txt", b"hi", "text/plain"), {}),
    (("a.mp3", b"", "audio/mpeg"), {}),
    (MEMO, {"language": "english"}),
    (MEMO, {"format": "docx"}),
])
def test_bad_input(client, key, providers, file, form):
    providers("groq")
    transcribe(client, key, file=file, expected=422, **form)


def test_no_speech_warns(client, key, providers, groq):
    providers("groq")
    groq.add(200, {"text": "", "segments": []})
    body = transcribe(client, key).json()
    assert body["_messages"] == [{"type": "WARNING", "value": "No speech was found in the audio."}]


def test_factory(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    assert get_transcribers(request) == []
    monkeypatch.setenv("CF_AI_ACCOUNT_ID", "a")
    monkeypatch.setenv("CF_AI_API_TOKEN", "t")
    monkeypatch.setenv("GROQ_API_KEY", "g")
    assert [t.provider for t in get_transcribers(request)] == [SttProvider.GROQ, SttProvider.CLOUDFLARE]
    monkeypatch.setenv("STT_PROVIDERS", "cloudflare")
    assert [t.provider for t in get_transcribers(request)] == [SttProvider.CLOUDFLARE]


def test_subtitle_timestamps():
    segments = [Segment(3661.5, 3662.25, "late"), Segment(0, 1, "")]
    assert to_vtt(segments) == "WEBVTT\n\n01:01:01.500 --> 01:01:02.250\nlate\n"
    assert to_srt(segments) == "1\n01:01:01,500 --> 01:01:02,250\nlate\n"
