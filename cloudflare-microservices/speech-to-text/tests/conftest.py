import asyncio
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiHttpAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from main import app
from transcriptions.providers.groq_whisper import GroqWhisper
from transcriptions.providers.workers_ai_whisper import WorkersAiWhisper
from transcriptions.transcription_cache_repository import TranscriptionCacheRepository
from transcriptions.transcription_router import get_transcription_service
from transcriptions.transcription_service import TranscriptionService

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ("GROQ_API_KEY", "GROQ_BASE_URL", "GROQ_STT_MODEL", "CF_AI_ACCOUNT_ID", "CF_AI_API_TOKEN",
            "CF_STT_MODEL", "STT_PROVIDERS", "AI_MODE")


class Fake:
    def __init__(self) -> None:
        self.replies: list[httpx.Response] = []
        self.requests: list[httpx.Request] = []

    def add(self, status: int, body: dict, headers=None) -> "Fake":
        self.replies.append(httpx.Response(status, json=body, headers=headers))
        return self

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        assert self.replies, f"unexpected call to {request.url}"
        return self.replies.pop(0)


GROQ_VERBOSE = {
    "text": " Hello there. General Kenobi.", "language": "english", "duration": 3.2,
    "segments": [{"id": 0, "start": 0.0, "end": 1.4, "text": " Hello there."},
                 {"id": 1, "start": 1.6, "end": 3.2, "text": " General Kenobi."}],
}
WORKERS_AI = {"success": True, "result": {
    "text": "Hello from Cloudflare.", "transcription_info": {"language": "en", "duration": 1.5},
    "segments": [{"start": 0.0, "end": 1.5, "text": "Hello from Cloudflare."}],
}}


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def groq() -> Fake:
    return Fake()


@pytest.fixture
def workers_ai() -> Fake:
    return Fake()


@pytest.fixture
def providers(database_path, groq, workers_ai):
    def install(*names: str) -> None:
        made = {
            "groq": lambda: GroqWhisper("k", "https://api.groq.com/openai/v1", "whisper-large-v3-turbo",
                                        httpx.MockTransport(groq.handler)),
            "cloudflare": lambda: WorkersAiWhisper(AiHttpAdapter("acct", "tok", httpx.MockTransport(workers_ai.handler))),
        }

        def service(request: Request) -> TranscriptionService:
            return TranscriptionService([made[n]() for n in names], TranscriptionCacheRepository(get_database(request)))

        app.dependency_overrides[get_transcription_service] = service

    return install


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["audio:transcribe"]))
    return {"X-Api-Key": plain}
