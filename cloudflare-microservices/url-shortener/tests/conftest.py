import asyncio
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase

from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    """A fresh SQLite file per test; the migrations run on first use."""
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.delenv("SHORT_URL_BASE", raising=False)
    return path


@pytest.fixture
def client(database_path) -> TestClient:
    # follow_redirects=False so tests see the 302 itself.
    return TestClient(app, follow_redirects=False)


def _create_key(database_path: str, name: str, scopes: list[str]) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(name, scopes))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _create_key(database_path, "app-one", ["links:read", "links:write"])


@pytest.fixture
def other_key(database_path) -> dict[str, str]:
    return _create_key(database_path, "app-two", ["links:read", "links:write"])


@pytest.fixture
def read_only_key(database_path) -> dict[str, str]:
    return _create_key(database_path, "dashboard", ["links:read"])
