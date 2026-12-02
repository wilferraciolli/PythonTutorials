import asyncio
import json
import re
import zlib
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiCandidate, DatabaseVectorStore, FallbackAI, OpenAICompatibleChatAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, UpstreamError, get_database

from main import app
from search.search_repository import SearchRepository
from search.search_router import get_search_service
from search.search_service import SearchService

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIMENSIONS = 64

# Words that mean the same thing share a dimension, so the fake embedder "understands"
# that a reimbursement is a refund, while keyword search does not.
CONCEPTS = {"refund": 0, "refunds": 0, "reimbursement": 0, "money": 0,
            "cancel": 1, "cancellation": 1, "terminate": 1,
            "ship": 2, "shipping": 2, "delivery": 2, "courier": 2}


class FakeEmbedder:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.fail = False

    async def __call__(self, texts: list[str]) -> list[list[float]]:
        if self.fail:
            raise UpstreamError("Workers AI returned 503")
        self.calls.append(texts)
        vectors = []
        for text in texts:
            vector = [0.0] * DIMENSIONS
            for word in re.findall(r"\w+", text.lower()):
                index = CONCEPTS.get(word, 3 + zlib.crc32(word.encode()) % (DIMENSIONS - 3))
                vector[index] += 1.0
            vectors.append(vector)
        return vectors


class FakeLlm:
    def __init__(self) -> None:
        self.replies: list[str] = []
        self.requests: list[dict] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": self.replies.pop(0)}}]})


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    return path


@pytest.fixture
def embedder() -> FakeEmbedder:
    return FakeEmbedder()


@pytest.fixture
def llm() -> FakeLlm:
    return FakeLlm()


@pytest.fixture
def model_name() -> dict:
    return {"value": "@cf/baai/bge-base-en-v1.5"}


@pytest.fixture
def client(database_path, embedder, llm, model_name) -> TestClient:
    adapter = OpenAICompatibleChatAdapter("k", "https://fake.invalid/v1", httpx.MockTransport(llm.handler))

    def service(request: Request) -> SearchService:
        db = get_database(request)
        return SearchService(SearchRepository(db), DatabaseVectorStore(db, "chunk"), embedder, model_name["value"],
                             lambda: FallbackAI([AiCandidate("groq", "llama-3.3-70b-versatile", adapter)]))

    app.dependency_overrides[get_search_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


def _key(database_path: str, name: str) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(name, ["search:read", "search:write"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _key(database_path, "app-one")


@pytest.fixture
def other_key(database_path) -> dict[str, str]:
    return _key(database_path, "app-two")
