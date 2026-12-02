import asyncio
import struct
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import SQLiteDatabase, get_database, get_file_store

from images.engines import ImgproxyEngine
from images.image_router import get_image_service
from images.image_service import ImageService
from main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def png(width: int, height: int) -> bytes:
    ihdr = struct.pack(">II", width, height) + b"\x08\x06\x00\x00\x00"
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00" + b"rest-of-png"


def jpeg_with_exif(width: int, height: int) -> bytes:
    def segment(marker: int, payload: bytes) -> bytes:
        return bytes([0xFF, marker]) + struct.pack(">H", len(payload) + 2) + payload

    app0 = segment(0xE0, b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00")
    exif = segment(0xE1, b"Exif\x00\x00GPS:-36.8485,174.7633;Camera:SN-12345")
    comment = segment(0xFE, b"secret comment")
    sof0 = segment(0xC0, b"\x08" + struct.pack(">HH", height, width) + b"\x03\x01\x22\x00\x02\x11\x01\x03\x11\x01")
    sos = segment(0xDA, b"\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00")
    return b"\xff\xd8" + app0 + exif + comment + sof0 + sos + b"PIXELDATA\xff\xd9"


class FakeImgproxy:
    def __init__(self) -> None:
        self.status = 200
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.status != 200:
            return httpx.Response(self.status, text="error")
        return httpx.Response(200, content=b"RIFF....WEBPresized:" + request.url.path.encode())


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    monkeypatch.setenv("FILE_STORE_MODE", "local")
    monkeypatch.setenv("FILES_DIR", str(tmp_path / "files"))
    return path


@pytest.fixture
def imgproxy() -> FakeImgproxy:
    return FakeImgproxy()


@pytest.fixture
def options() -> dict:
    return {"engines": True}


@pytest.fixture
def client(database_path, imgproxy, options) -> TestClient:
    def service(request: Request) -> ImageService:
        engines = [ImgproxyEngine("https://imgproxy.home.example", "https://img.example.com", "0a0b", "0c0d",
                                  httpx.MockTransport(imgproxy.handler))] if options["engines"] else []
        return ImageService(engines, get_database(request), get_file_store(request), "https://img.example.com")

    app.dependency_overrides[get_image_service] = service
    yield TestClient(app)
    app.dependency_overrides.clear()


def _key(database_path: str, name: str) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(name, ["images:write"]))
    return {"X-Api-Key": plain}


@pytest.fixture
def key(database_path) -> dict[str, str]:
    return _key(database_path, "me")


@pytest.fixture
def other_key(database_path) -> dict[str, str]:
    return _key(database_path, "someone-else")
