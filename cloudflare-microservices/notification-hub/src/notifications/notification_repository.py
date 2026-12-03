import json
from datetime import datetime
from typing import Any, Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from notifications.enums import NotificationStatus
from notifications.models import NotificationModel


class NotificationRepository:
    """SQL for the `notifications` table: the send history."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(self, model: NotificationModel) -> NotificationModel:
        await self.db.execute(
            "INSERT INTO notifications (id, title, message, priority, url, tags, dedupe_key, status, deliveries, "
            "sender_key_id, created_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (model.id, model.title, model.message, model.priority.value, model.url, json.dumps(model.tags),
             model.dedupe_key, model.status.value, json.dumps([d.model_dump(mode="json") for d in model.deliveries]),
             model.sender_key_id, to_db_datetime(model.created_date)),
        )
        return model

    async def get_by_id(self, notification_id: str) -> Optional[NotificationModel]:
        return self._to_model(await self.db.fetch_one("SELECT * FROM notifications WHERE id = ?", (notification_id,)))

    async def list_recent(self, limit: int, offset: int) -> list[NotificationModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM notifications ORDER BY created_date DESC, id LIMIT ? OFFSET ?", (limit, offset))
        return [self._to_model(row) for row in rows]

    async def find_delivered_since(self, dedupe_key: str, since: datetime) -> Optional[NotificationModel]:
        """The latest notification with this key that reached at least one channel since `since`."""
        row = await self.db.fetch_one(
            "SELECT * FROM notifications WHERE dedupe_key = ? AND created_date >= ? AND status IN (?, ?) "
            "ORDER BY created_date DESC LIMIT 1",
            (dedupe_key, to_db_datetime(since), NotificationStatus.SENT.value, NotificationStatus.PARTIAL.value),
        )
        return self._to_model(row)

    @staticmethod
    def _to_model(row: Optional[dict[str, Any]]) -> Optional[NotificationModel]:
        return NotificationModel(**row) if row else None
