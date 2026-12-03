import json
from datetime import datetime
from typing import Any, Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from webhooks.enums import ForwardStatus
from webhooks.models import EventModel, InboxModel

_INBOX = ("id", "name", "token", "verification", "signing_secret", "signature_header", "forward_url",
          "owner_key_id", "created_date")
_EVENT = ("id", "inbox_id", "received_date", "method", "query", "headers", "content_type", "body", "body_encoding",
          "size_bytes", "signature_valid", "forward_status", "forward_attempts", "next_attempt_date",
          "last_forward_status", "last_forward_error")


def _db(value: Any) -> Any:
    if isinstance(value, datetime):
        return to_db_datetime(value)
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, dict):
        return json.dumps(value)
    if hasattr(value, "value"):
        return value.value
    return value


def _upsert(table: str, columns: tuple[str, ...]) -> str:
    return (f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))}) "
            f"ON CONFLICT(id) DO UPDATE SET {', '.join(f'{c} = excluded.{c}' for c in columns if c != 'id')}")


class WebhookRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    # --- inboxes -------------------------------------------------------------

    async def save_inbox(self, inbox: InboxModel) -> InboxModel:
        await self.db.execute(_upsert("inboxes", _INBOX), tuple(_db(getattr(inbox, c)) for c in _INBOX))
        return inbox

    async def get_inbox(self, inbox_id: str) -> Optional[InboxModel]:
        row = await self.db.fetch_one("SELECT * FROM inboxes WHERE id = ?", (inbox_id,))
        return InboxModel(**row) if row else None

    async def get_inbox_by_token(self, token: str) -> Optional[InboxModel]:
        row = await self.db.fetch_one("SELECT * FROM inboxes WHERE token = ?", (token,))
        return InboxModel(**row) if row else None

    async def list_inboxes(self, owner_key_id: str) -> list[InboxModel]:
        rows = await self.db.fetch_all("SELECT * FROM inboxes WHERE owner_key_id = ? ORDER BY name", (owner_key_id,))
        return [InboxModel(**row) for row in rows]

    async def delete_inbox(self, inbox_id: str) -> None:
        await self.db.batch([("DELETE FROM events WHERE inbox_id = ?", (inbox_id,)),
                             ("DELETE FROM inboxes WHERE id = ?", (inbox_id,))])

    async def count_events(self, inbox_id: str) -> int:
        row = await self.db.fetch_one("SELECT COUNT(*) AS n FROM events WHERE inbox_id = ?", (inbox_id,))
        return row["n"]

    # --- events --------------------------------------------------------------

    async def save_event(self, event: EventModel) -> EventModel:
        await self.db.execute(_upsert("events", _EVENT), tuple(_db(getattr(event, c)) for c in _EVENT))
        return event

    async def get_event(self, event_id: str) -> Optional[EventModel]:
        row = await self.db.fetch_one("SELECT * FROM events WHERE id = ?", (event_id,))
        return EventModel(**row) if row else None

    async def list_events(self, inbox_id: str, limit: int, offset: int) -> list[EventModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM events WHERE inbox_id = ? ORDER BY received_date DESC, id LIMIT ? OFFSET ?",
            (inbox_id, limit, offset))
        return [EventModel(**row) for row in rows]

    async def due_for_retry(self, now: datetime, limit: int) -> list[EventModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM events WHERE forward_status IN (?, ?) AND next_attempt_date <= ? "
            "ORDER BY next_attempt_date LIMIT ?",
            (ForwardStatus.PENDING.value, ForwardStatus.FAILED.value, to_db_datetime(now), limit))
        return [EventModel(**row) for row in rows]

    async def delete_events_before(self, before: datetime) -> None:
        await self.db.execute("DELETE FROM events WHERE received_date < ?", (to_db_datetime(before),))
