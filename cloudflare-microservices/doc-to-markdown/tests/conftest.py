import asyncio
from pathlib import Path

import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database

from conversions.conversion_cache_repository import ConversionCacheRepository
from conversions.conversion_router import get_conversion_service
from conversions.conversion_service import ConversionService
from conversions.converters.basic import BasicConverter
from conversions.enums import Converter
from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.delenv("CF_AI_ACCOUNT_ID", raising=False)
    monkeypatch.delenv("CF_AI_API_TOKEN", raising=False)
    return path


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create("tests", ["documents:convert"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def with_cloudflare(database_path):
    """Install a CLOUDFLARE converter (usually a CloudflareRestConverter on a MockTransport)."""

    def install(converter) -> None:
        def service(request: Request) -> ConversionService:
            converters = {Converter.BASIC: BasicConverter(), Converter.CLOUDFLARE: converter}
            return ConversionService(converters, ConversionCacheRepository(get_database(request)))

        app.dependency_overrides[get_conversion_service] = service

    return install
