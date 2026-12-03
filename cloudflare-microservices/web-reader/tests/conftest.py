import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_ai import AiCandidate, FallbackAI, OpenAICompatibleChatAdapter
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from main import app
from reader.fetcher import PageFetcher
from reader.reader_router import get_reader_service
from reader.reader_service import ReaderService
from reader.renderer import BrowserRenderer

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Web:
    def __init__(self) -> None:
        self.pages: dict[str, tuple[int, str, str]] = {}
        self.requests: list[str] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(str(request.url))
        status, content_type, body = self.pages.get(str(request.url), (404, "text/plain", "not found"))
        if status in (301, 302):
            return httpx.Response(status, headers={"location": body})
        return httpx.Response(status, text=body, headers={"content-type": content_type})


class Recorder:
    def __init__(self, reply) -> None:
        self.reply = reply
        self.requests: list[dict] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(json.loads(request.content))
        return self.reply(self.requests[-1])


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in ("CF_ACCOUNT_ID", "CF_BROWSER_API_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def web() -> Web:
    return Web()


@pytest.fixture
def browser() -> Recorder:
    html = "<html><head><title>Rendered</title></head><body><main><p>" + "Loaded by JavaScript. " * 20 + "</p></main></body></html>"
    return Recorder(lambda body: httpx.Response(200, json={"success": True, "result": html}))


@pytest.fixture
def llm() -> Recorder:
    answer = {"price": 19.99, "currency": "NZD", "invented": "dropped"}
    return Recorder(lambda body: httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(answer)}}]}))


@pytest.fixture
def service_options() -> dict:
    return {"renderer": True}


@pytest.fixture
def client(database_path, web, browser, llm, service_options) -> TestClient:
    chat = OpenAICompatibleChatAdapter("k", "https://fake.invalid/v1", httpx.MockTransport(llm.handler))

    def service(request: Request) -> ReaderService:
        renderer = BrowserRenderer("acct", "tok", httpx.MockTransport(browser.handler)) \
            if service_options["renderer"] else None
        return ReaderService(PageFetcher(get_database(request), 10, httpx.MockTransport(web.handler)), renderer,
                             lambda: FallbackAI([AiCandidate("groq", "llama-3.3-70b", chat)]))

    app.dependency_overrides[get_reader_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["web:read"]))
    return {"X-Api-Key": plain}
