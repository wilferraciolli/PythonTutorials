import asyncio
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase

from main import app
from webhooks.forwarder import Forwarder
from webhooks.webhook_repository import WebhookRepository
from webhooks.webhook_router import get_webhook_service
from webhooks.webhook_service import WebhookService

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Target:
    """The app events are relayed to."""

    def __init__(self) -> None:
        self.status = 200
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(self.status, text="ok")


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    return path


@pytest.fixture
def target() -> Target:
    return Target()


@pytest.fixture
def service(database_path, target) -> WebhookService:
    return WebhookService(WebhookRepository(SQLiteDatabase(database_path)),
                          Forwarder(httpx.MockTransport(target.handler)), "https://hooks.example.com")


@pytest.fixture
def client(service) -> TestClient:
    def override(request: Request) -> WebhookService:
        return service

    app.dependency_overrides[get_webhook_service] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def _key(database_path: str, name: str) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(
        name, ["webhooks:read", "webhooks:write", "webhooks:run"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _key(database_path, "me")


@pytest.fixture
def other_key(database_path) -> dict[str, str]:
    return _key(database_path, "someone-else")
