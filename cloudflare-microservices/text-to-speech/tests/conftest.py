import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_file_store

from main import app
from speech.engines import AuraEngine, OpenAiSpeechEngine
from speech.speech_router import get_speech_service
from speech.speech_service import SpeechService

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class FakeTts:
    """Answers each request with fake MP3 bytes that encode what was asked, or a queued error status."""

    def __init__(self, tag: str) -> None:
        self.tag = tag
        self.statuses: list[int] = []
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.statuses:
            return httpx.Response(self.statuses.pop(0), json={"error": "nope"})
        body = json.loads(request.content)
        said = body.get("text") or body.get("input")
        return httpx.Response(200, content=f"ID3{self.tag}:{said}".encode(), headers={"content-type": "audio/mpeg"})


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.setenv("FILE_STORE_MODE", "local")
    monkeypatch.setenv("FILES_DIR", str(tmp_path / "files"))
    for name in ("TTS_PROVIDERS", "CF_AI_ACCOUNT_ID", "CF_AI_API_TOKEN", "TTS_OPENAI_BASE_URL", "PUBLIC_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def aura() -> FakeTts:
    return FakeTts("aura")


@pytest.fixture
def piper() -> FakeTts:
    return FakeTts("piper")


@pytest.fixture
def engines(database_path, aura, piper):
    def install(*names: str) -> None:
        made = {"aura": lambda: AuraEngine("acct", "tok", transport=httpx.MockTransport(aura.handler)),
                "piper": lambda: OpenAiSpeechEngine("https://tts.home.example/v1", "none", "piper", "en_GB-alan",
                                                    httpx.MockTransport(piper.handler))}

        def service(request: Request) -> SpeechService:
            return SpeechService([made[n]() for n in names], get_file_store(request), "https://tts.example.com")

        app.dependency_overrides[get_speech_service] = service

    return install


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["speech:create"]))
    return {"X-Api-Key": plain}
