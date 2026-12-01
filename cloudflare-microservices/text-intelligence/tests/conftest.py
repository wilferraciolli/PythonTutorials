import asyncio
import json
from pathlib import Path
from typing import Callable, Optional

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiCandidate, FallbackAI, OpenAICompatibleChatAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from main import app
from text.analysis_cache_repository import AnalysisCacheRepository
from text.text_router import get_text_service
from text.text_service import TextService

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Provider settings that could leak in from a developer's .env.
AI_SETTINGS = ("GROQ_API_KEY", "GROQ_BASE_URL", "GROQ_MODEL", "CF_AI_ACCOUNT_ID", "CF_AI_API_TOKEN",
               "CF_AI_MODEL", "LOCAL_LLM_MODEL", "AI_PROVIDERS", "AI_MODE", "ANALYSIS_CACHE")


class FakeProvider:
    """
    An OpenAI-compatible chat API (what Groq speaks) behind httpx.MockTransport.
    Queue replies with `answer(...)`, an HTTP status with `fail(...)`; every
    request body is kept in `requests`.
    """

    def __init__(self) -> None:
        self.replies: list[tuple[int, str]] = []
        self.requests: list[dict] = []

    def answer(self, content: dict | str) -> "FakeProvider":
        self.replies.append((200, content if isinstance(content, str) else json.dumps(content)))
        return self

    def fail(self, status: int) -> "FakeProvider":
        self.replies.append((status, ""))
        return self

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(json.loads(request.content))
        if not self.replies:
            raise AssertionError("the fake provider was asked more often than expected")
        status, content = self.replies.pop(0)
        if status != 200:
            return httpx.Response(status, json={"error": {"message": "rate limited"}})
        return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": content}}]})

    def candidate(self, provider: str, model: str) -> AiCandidate:
        adapter = OpenAICompatibleChatAdapter("test-key", "https://fake.invalid/v1", httpx.MockTransport(self.handler))
        return AiCandidate(provider, model, adapter)

    @property
    def last_user_message(self) -> str:
        return self.requests[-1]["messages"][1]["content"]


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in AI_SETTINGS:
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def groq() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def workers_ai() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def use_providers(database_path) -> Callable[..., None]:
    """Make the app talk to fake providers, in the order given."""

    def install(*candidates: AiCandidate, cache_enabled: bool = True) -> None:
        def service(request: Request) -> TextService:
            return TextService(lambda: FallbackAI(candidates), AnalysisCacheRepository(get_database(request)),
                               cache_enabled)

        app.dependency_overrides[get_text_service] = service

    yield install
    app.dependency_overrides.clear()


@pytest.fixture
def client(database_path) -> TestClient:
    return TestClient(app)


def _create_key(database_path: str, scopes: list[str]) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", scopes))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _create_key(database_path, ["text:analyse"])


@pytest.fixture
def wrong_scope_key(database_path) -> dict[str, str]:
    return _create_key(database_path, ["links:read"])


def post(client: TestClient, key: dict, path: str, body: dict, expected: Optional[int] = 200) -> dict:
    response = client.post(f"/api{path}", json=body, headers=key)
    if expected is not None:
        assert response.status_code == expected, response.text
    return response.json()
