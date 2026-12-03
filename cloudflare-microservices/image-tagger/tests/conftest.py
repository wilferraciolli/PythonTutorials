import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from images.image_router import get_image_service
from images.image_service import AnalysisCache, ImageService
from images.providers import GeminiVision, GroqVision
from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent

GOOD = {"caption": "A ginger cat asleep on a laptop keyboard.", "alt_text": "Ginger cat sleeping on a laptop",
        "tags": ["Cat", "laptop", "cat", "sleeping", " "], "objects": ["cat", "laptop"],
        "text_in_image": "", "nsfw": False, "nsfw_reason": None}


class Fake:
    def __init__(self) -> None:
        self.replies: list[httpx.Response] = []
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        assert self.replies, "unexpected call"
        return self.replies.pop(0)

    def groq(self, content) -> "Fake":
        text = content if isinstance(content, str) else json.dumps(content)
        self.replies.append(httpx.Response(200, json={"choices": [{"message": {"content": text}}]}))
        return self

    def gemini(self, content) -> "Fake":
        self.replies.append(httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": json.dumps(content)}]}}]}))
        return self

    def status(self, code: int) -> "Fake":
        self.replies.append(httpx.Response(code, json={}))
        return self


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in ("GROQ_API_KEY", "GEMINI_API_KEY", "IMAGE_PROVIDERS"):
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def groq() -> Fake:
    return Fake()


@pytest.fixture
def gemini() -> Fake:
    return Fake()


@pytest.fixture
def providers(database_path, groq, gemini):
    def install(*names: str) -> None:
        made = {"groq": lambda: GroqVision("k", "https://api.groq.com/openai/v1", "llama-4-scout",
                                           httpx.MockTransport(groq.handler)),
                "gemini": lambda: GeminiVision("k", "gemini-2.5-flash", httpx.MockTransport(gemini.handler))}

        def service(request: Request) -> ImageService:
            return ImageService([made[n]() for n in names], AnalysisCache(get_database(request)))

        app.dependency_overrides[get_image_service] = service

    return install


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["images:analyse"]))
    return {"X-Api-Key": plain}
