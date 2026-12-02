import asyncio
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase

from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def files_dir(tmp_path) -> Path:
    return tmp_path / "files"


@pytest.fixture
def database_path(tmp_path, monkeypatch, files_dir) -> str:
    """The real wiring: SQLite and a local FileStore folder, both per test."""
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.setenv("FILE_STORE_MODE", "local")
    monkeypatch.setenv("FILES_DIR", str(files_dir))
    monkeypatch.setenv("PASSWORD_ITERATIONS", "1000")  # fast tests
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    return path


@pytest.fixture
def client(database_path) -> TestClient:
    return TestClient(app)


def _key(database_path: str, name: str) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(name, ["drops:write", "drops:run"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _key(database_path, "me")


@pytest.fixture
def other_key(database_path) -> dict[str, str]:
    return _key(database_path, "someone-else")
