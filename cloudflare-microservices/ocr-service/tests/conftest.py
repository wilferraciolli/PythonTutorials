import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from main import app
from ocr.ocr_cache_repository import OcrCacheRepository
from ocr.ocr_router import get_ocr_service
from ocr.ocr_service import OcrService
from ocr.providers.gemini import GeminiOcr
from ocr.providers.groq_vision import GroqVisionOcr
from ocr.providers.ocrspace import OcrSpaceOcr

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROVIDER_SETTINGS = ("GROQ_API_KEY", "GEMINI_API_KEY", "OCRSPACE_API_KEY", "OCR_PROVIDERS", "GROQ_VISION_MODEL",
                     "GEMINI_MODEL", "GROQ_BASE_URL")


class FakeHttp:
    """Queued HTTP replies for one provider, recorded requests."""

    def __init__(self) -> None:
        self.replies: list[httpx.Response] = []
        self.requests: list[httpx.Request] = []

    def reply(self, status: int = 200, body=None, headers=None) -> "FakeHttp":
        self.replies.append(httpx.Response(status, json=body if body is not None else {}, headers=headers))
        return self

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        assert self.replies, f"unexpected call to {request.url}"
        return self.replies.pop(0)

    @property
    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handler)


def groq_reply(text: str) -> dict:
    return {"choices": [{"message": {"role": "assistant", "content": text}}]}


def gemini_reply(pages: list[str]) -> dict:
    payload = json.dumps({"pages": [{"page": i + 1, "text": t} for i, t in enumerate(pages)]})
    return {"candidates": [{"content": {"parts": [{"text": payload}], "role": "model"}}]}


def ocrspace_reply(pages: list[str]) -> dict:
    return {"ParsedResults": [{"ParsedText": t, "FileParseExitCode": 1} for t in pages], "OCRExitCode": 1,
            "IsErroredOnProcessing": False}


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in PROVIDER_SETTINGS:
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["ocr:read"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def groq() -> FakeHttp:
    return FakeHttp()


@pytest.fixture
def gemini() -> FakeHttp:
    return FakeHttp()


@pytest.fixture
def ocrspace() -> FakeHttp:
    return FakeHttp()


@pytest.fixture
def backends(database_path, groq, gemini, ocrspace):
    """Use these fake-backed providers, in the order given by name."""

    def install(*names: str) -> None:
        made = {
            "groq": lambda: GroqVisionOcr("k", "https://api.groq.com/openai/v1", "llama-4-scout", groq.transport),
            "gemini": lambda: GeminiOcr("k", "gemini-2.5-flash", gemini.transport),
            "ocrspace": lambda: OcrSpaceOcr("k", transport=ocrspace.transport),
        }

        def service(request: Request) -> OcrService:
            return OcrService([made[name]() for name in names], OcrCacheRepository(get_database(request)))

        app.dependency_overrides[get_ocr_service] = service

    return install
