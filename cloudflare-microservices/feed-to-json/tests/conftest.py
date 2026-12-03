import asyncio
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from feeds.feed_router import get_feed_service
from feeds.feed_service import FeedService
from feeds.fetcher import FeedFetcher
from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Web:
    """url -> (status, content type, body), with redirects as (301/302, "", target)."""

    def __init__(self) -> None:
        self.pages: dict[str, tuple[int, str, str]] = {}
        self.requests: list[str] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(str(request.url))
        status, content_type, body = self.pages.get(str(request.url), (404, "text/plain", "not found"))
        if status in (301, 302):
            return httpx.Response(status, headers={"location": body})
        return httpx.Response(status, text=body, headers={"content-type": content_type})


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    return path


@pytest.fixture
def web() -> Web:
    return Web()


@pytest.fixture
def client(database_path, web) -> TestClient:
    def service(request: Request) -> FeedService:
        return FeedService(FeedFetcher(get_database(request), 15, httpx.MockTransport(web.handler)))

    app.dependency_overrides[get_feed_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["feeds:read"]))
    return {"X-Api-Key": plain}
