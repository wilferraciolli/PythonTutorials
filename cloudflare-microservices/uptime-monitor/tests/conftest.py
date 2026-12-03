import asyncio
from pathlib import Path
from typing import Optional

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase

from main import app
from monitors.monitor_repository import MonitorRepository
from monitors.monitor_router import get_monitor_service
from monitors.monitor_service import MonitorService
from monitors.prober import Prober

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Sites:
    """The websites being monitored: url -> (status, body), or an exception to raise."""

    def __init__(self) -> None:
        self.responses: dict[str, object] = {}
        self.requests: list[httpx.Request] = []

    def set(self, url: str, status: int = 200, body: str = "ok") -> None:
        self.responses[url] = (status, body)

    def fail(self, url: str, exc: Exception) -> None:
        self.responses[url] = exc

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        answer = self.responses.get(str(request.url), (404, "not found"))
        if isinstance(answer, Exception):
            raise answer
        status, body = answer
        return httpx.Response(status, text=body)


class RecordingNotifier:
    def __init__(self) -> None:
        self.alerts: list[dict] = []
        self.ok = True

    async def notify(self, title, message, priority, dedupe_key, url: Optional[str] = None) -> bool:
        self.alerts.append({"title": title, "message": message, "priority": priority, "dedupe_key": dedupe_key})
        return self.ok


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in ("NOTIFY_URL", "NOTIFY_API_KEY", "PUBLIC_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def sites() -> Sites:
    return Sites()


@pytest.fixture
def notifier() -> RecordingNotifier:
    return RecordingNotifier()


@pytest.fixture
def service(database_path, sites, notifier) -> MonitorService:
    """The service the app uses, also handy to call `run(now=...)` directly."""
    return MonitorService(MonitorRepository(SQLiteDatabase(database_path)),
                          Prober(httpx.MockTransport(sites.handler)), notifier, "https://uptime.example.com")


@pytest.fixture
def client(service) -> TestClient:
    def override(request: Request) -> MonitorService:
        return service

    app.dependency_overrides[get_monitor_service] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(
        "tests", ["monitors:read", "monitors:write", "monitors:run"]))
    return {"X-Api-Key": plain}
