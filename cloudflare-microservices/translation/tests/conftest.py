import asyncio
import json
from pathlib import Path
from typing import Callable, Optional

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiCandidate, AiHttpAdapter, FallbackAI, OpenAICompatibleChatAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from main import app
from translations.engines import LlmEngine, M2m100Engine
from translations.schemas import EngineName
from translations.translation_router import get_translation_service
from translations.translation_service import TranslationCache, TranslationService

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class FakeTranslator:
    """
    A chat API that "translates" each string in the JSON array to `prefix + string`,
    keeping ⟦n⟧ markers, unless `mangle` rewrites the output.
    """

    def __init__(self) -> None:
        self.prefix = "PT:"
        self.mangle: Optional[Callable[[list[str]], list[str]]] = None
        self.raw: list[str] = []          # replies sent verbatim first (bad JSON etc.)
        self.requests: list[dict] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        if self.raw:
            content = self.raw.pop(0)
        else:
            texts = json.loads(body["messages"][1]["content"])
            out = [self.prefix + text for text in texts]
            content = json.dumps({"source": "en", "translations": self.mangle(out) if self.mangle else out})
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


class FakeM2m100:
    def __init__(self) -> None:
        self.requests: list[dict] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        return httpx.Response(200, json={"success": True, "result": {"translated_text": "m2m:" + body["text"]}})


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    return path


@pytest.fixture
def translator() -> FakeTranslator:
    return FakeTranslator()


@pytest.fixture
def m2m() -> FakeM2m100:
    return FakeM2m100()


@pytest.fixture
def client(database_path, translator, m2m) -> TestClient:
    chat = OpenAICompatibleChatAdapter("k", "https://fake.invalid/v1", httpx.MockTransport(translator.handler))
    workers_ai = AiHttpAdapter("acct", "tok", httpx.MockTransport(m2m.handler))

    def service(request: Request) -> TranslationService:
        engines = {EngineName.LLM: LlmEngine(lambda: FallbackAI([AiCandidate("groq", "llama-3.3-70b", chat)])),
                   EngineName.M2M100: M2m100Engine(lambda: workers_ai)}
        return TranslationService(engines, TranslationCache(get_database(request)))

    app.dependency_overrides[get_translation_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["text:translate"]))
    return {"X-Api-Key": plain}
