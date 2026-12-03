import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiCandidate, FallbackAI, OpenAICompatibleChatAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase

from extractions.extraction_router import get_extraction_service
from extractions.extraction_service import ExtractionService
from extractions.ocr_client import OcrClient
from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ("GROQ_API_KEY", "GROQ_BASE_URL", "GROQ_MODEL", "CF_AI_ACCOUNT_ID", "CF_AI_API_TOKEN", "CF_AI_MODEL",
            "AI_PROVIDERS", "OCR_SERVICE_URL", "OCR_SERVICE_API_KEY")


class Fake:
    """Queued HTTP replies, recorded requests."""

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


class FakeLlm(Fake):
    def answer(self, content) -> "FakeLlm":
        text = content if isinstance(content, str) else json.dumps(content)
        return self.add(200, {"choices": [{"message": {"role": "assistant", "content": text}}]})


class FakeOcr(Fake):
    def text(self, full_text: str, provider: str = "GEMINI") -> "FakeOcr":
        return self.add(200, {"_data": {"ocrResult": {"full_text": full_text, "provider": provider}},
                              "_metadata": {}, "_metaLinks": {}, "_messages": []})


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
def llm() -> FakeLlm:
    return FakeLlm()


@pytest.fixture
def ocr() -> FakeOcr:
    return FakeOcr()


@pytest.fixture
def client(database_path, llm, ocr) -> TestClient:
    def service() -> ExtractionService:
        adapter = OpenAICompatibleChatAdapter("k", "https://fake.invalid/v1", httpx.MockTransport(llm.handler))
        ai = FallbackAI([AiCandidate("groq", "llama-3.3-70b-versatile", adapter)])
        ocr_client = OcrClient("https://ocr.example.com", "wtk_ocr", httpx.MockTransport(ocr.handler))
        return ExtractionService(lambda: ai, lambda: ocr_client)

    app.dependency_overrides[get_extraction_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["extractions:create"]))
    return {"X-Api-Key": plain}
