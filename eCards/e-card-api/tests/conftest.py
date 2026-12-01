import os
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ["MIGRATIONS_DIR"] = str(ROOT / "migrations")
os.environ["PAYMENT_MODE"] = "fake"
os.environ["EMAIL_MODE"] = "log"
os.environ.pop("CRON_SECRET", None)

from fastapi.testclient import TestClient  # noqa: E402
from wiltech_labs_core import MemoryEmailSender  # noqa: E402

from core.emails import get_app_email_sender  # noqa: E402

from main import app  # noqa: E402


@pytest.fixture
def emails() -> MemoryEmailSender:
    return MemoryEmailSender()


@pytest.fixture
def client(tmp_path, emails, monkeypatch):
    # A fresh database and file folder per test (migrations run on first use).
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / f"{uuid.uuid4()}.db"))
    monkeypatch.setenv("FILES_DIR", str(tmp_path / "files"))
    app.dependency_overrides[get_app_email_sender] = lambda: emails
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def guest_headers() -> dict[str, str]:
    return {"X-Guest-Token": uuid.uuid4().hex + uuid.uuid4().hex}


# A 1x1 two-frame animated GIF.
ANIMATED_GIF = bytes.fromhex(
    "474946383961010001008000000000ffffff21ff0b4e45545343415045322e300301000000"
    "21f90404000000002c00000000010001000002024401002c000000000100010000020244010" "03b"
)
