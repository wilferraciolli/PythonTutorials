import asyncio
import json
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database, get_file_store

from main import app
from renders.engines import BrowserRenderingEngine, GotenbergEngine
from renders.render_router import get_render_service
from renders.render_service import RenderService

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class FakeEngine:
    """Answers with fake file bytes, or a queued error status; records requests."""

    def __init__(self, tag: str) -> None:
        self.tag = tag
        self.statuses: list[int] = []
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.statuses:
            return httpx.Response(self.statuses.pop(0), json={"errors": ["nope"]})
        kind = "application/pdf" if request.url.path.endswith(("/pdf", "/url", "/html")) and \
            "screenshot" not in request.url.path else "image/png"
        return httpx.Response(200, content=f"{self.tag}:{request.url.path}".encode(), headers={"content-type": kind})

    def json_body(self, index: int = 0) -> dict:
        return json.loads(self.requests[index].content)


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.setenv("FILE_STORE_MODE", "local")
    monkeypatch.setenv("FILES_DIR", str(tmp_path / "files"))
    for name in ("RENDER_PROVIDERS", "CF_ACCOUNT_ID", "CF_BROWSER_API_TOKEN", "GOTENBERG_URL", "PUBLIC_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def cloudflare() -> FakeEngine:
    return FakeEngine("cf")


@pytest.fixture
def gotenberg() -> FakeEngine:
    return FakeEngine("gotenberg")


@pytest.fixture
def engines(database_path, cloudflare, gotenberg):
    def install(*names: str) -> None:
        made = {"cloudflare": lambda: BrowserRenderingEngine("acct", "tok", httpx.MockTransport(cloudflare.handler)),
                "gotenberg": lambda: GotenbergEngine("https://gotenberg.home.example",
                                                     httpx.MockTransport(gotenberg.handler))}

        def service(request: Request) -> RenderService:
            return RenderService([made[n]() for n in names], get_database(request), get_file_store(request),
                                 "https://render.example.com")

        app.dependency_overrides[get_render_service] = service

    return install


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(
        "tests", ["renders:create", "renders:run"]))
    return {"X-Api-Key": plain}
