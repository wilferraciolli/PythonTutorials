import asyncio
from pathlib import Path

import httpx
import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from wiltech_labs_auth import ApiKeyRepository
from wiltech_labs_core import MemoryEmailSender, SQLiteDatabase, get_database

from main import app
from notifications.channels.senders import DiscordSender, EmailChannel, NtfySender, SlackSender, TelegramSender
from notifications.notification_repository import NotificationRepository
from notifications.notification_router import get_notification_service
from notifications.notification_service import NotificationService

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "DISCORD_WEBHOOK_URL", "SLACK_WEBHOOK_URL", "NTFY_TOPIC",
            "NTFY_URL", "NTFY_TOKEN", "EMAIL_TO", "EMAIL_MODE", "RESEND_API_KEY", "EMAIL_FROM")


class Recorder:
    """One HTTP endpoint: answers with `status` (or raises), and records every request."""

    def __init__(self, status: int = 200) -> None:
        self.status = status
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(self.status, json={"ok": self.status < 400})

    @property
    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handler)


@pytest.fixture
def database_path(tmp_path, monkeypatch) -> str:
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", path)
    monkeypatch.setenv("MIGRATIONS_DIR", str(PROJECT_ROOT / "migrations"))
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)
    return path


@pytest.fixture
def endpoints() -> dict[str, Recorder]:
    return {name: Recorder() for name in ("telegram", "discord", "slack", "ntfy")}


@pytest.fixture
def mailbox() -> MemoryEmailSender:
    return MemoryEmailSender()


@pytest.fixture
def channels(database_path, endpoints, mailbox):
    """Configure these channels, backed by recorders."""

    def install(*names: str) -> None:
        made = {
            "telegram": lambda: TelegramSender("123:SECRET", "42", endpoints["telegram"].transport),
            "discord": lambda: DiscordSender("https://discord.com/api/webhooks/1/x", endpoints["discord"].transport),
            "slack": lambda: SlackSender("https://hooks.slack.com/services/x", endpoints["slack"].transport),
            "ntfy": lambda: NtfySender("https://ntfy.sh", "home-alerts", "tk_1", endpoints["ntfy"].transport),
            "email": lambda: EmailChannel(mailbox, ("me@example.com",)),
        }

        def service(request: Request) -> NotificationService:
            senders = {sender.channel: sender for sender in (made[n]() for n in names)}
            return NotificationService(senders, NotificationRepository(get_database(request)))

        app.dependency_overrides[get_notification_service] = service

    return install


@pytest.fixture
def client(database_path) -> TestClient:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def key(database_path) -> dict[str, str]:
    _, plain = asyncio.run(ApiKeyRepository(SQLiteDatabase(database_path)).create(
        "tests", ["notifications:send", "notifications:read"]))
    return {"X-Api-Key": plain}
