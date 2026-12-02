"""
How long eCards keeps things (FEATURES.md, "Trust, safety & privacy"):

- A bought card's content (texts, pictures, sound, recipients' notes and
  replies) is cleared CARD_RETENTION_DAYS after its last delivery. The order
  stays as an accounting record; the recipients' links show the card has
  expired.
- A guest's drafts untouched for GUEST_DRAFT_RETENTION_DAYS are deleted, with
  the guest's uploads that no card uses. Signed-in users' drafts are kept.

Run by the same scheduler as the dispatcher: `POST /api/jobs/retention`, or
the local loop in main.py.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from starlette.requests import HTTPConnection
from wiltech_labs_core import Database, FileStore, get_database, get_file_store
from wiltech_labs_rest import to_db_datetime, utc_now

from cards.enums import CardStatus
from deliveries.enums import DeliveryStatus

CARD_RETENTION_DAYS = 365
GUEST_DRAFT_RETENTION_DAYS = 90

# Deliveries that can still go out; a card with any of these is never cleared.
_PENDING = (DeliveryStatus.PENDING_PAYMENT.value, DeliveryStatus.SCHEDULED.value, DeliveryStatus.SENDING.value)


@dataclass(frozen=True)
class RetentionResult:
    cards_cleared: int
    drafts_deleted: int
    uploads_deleted: int


class RetentionService:
    def __init__(self, db: Database, files: FileStore) -> None:
        self.db = db
        self.files = files

    async def run(self, now: Optional[datetime] = None) -> RetentionResult:
        now = now or utc_now()
        cleared = await self._clear_old_cards(to_db_datetime(now - timedelta(days=CARD_RETENTION_DAYS)))
        drafts = await self._delete_stale_guest_drafts(to_db_datetime(now - timedelta(days=GUEST_DRAFT_RETENTION_DAYS)))
        uploads = await self._delete_orphan_uploads(to_db_datetime(now - timedelta(days=GUEST_DRAFT_RETENTION_DAYS)))
        return RetentionResult(cards_cleared=cleared, drafts_deleted=drafts, uploads_deleted=uploads)

    async def _clear_old_cards(self, before: str) -> int:
        placeholders = ", ".join("?" for _ in _PENDING)
        rows = await self.db.fetch_all(
            "SELECT c.id FROM cards c WHERE c.status = ?"
            " AND EXISTS (SELECT 1 FROM deliveries d WHERE d.card_id = c.id)"
            f" AND NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.card_id = c.id AND d.status IN ({placeholders}))"
            " AND (SELECT MAX(COALESCE(d.sent_at, d.scheduled_at)) FROM deliveries d WHERE d.card_id = c.id) < ?",
            (CardStatus.ORDERED.value, *_PENDING, before),
        )
        for row in rows:
            card_id = row["id"]
            await self.db.batch([
                ("DELETE FROM replies WHERE delivery_id IN (SELECT id FROM deliveries WHERE card_id = ?)", (card_id,)),
                (
                    "UPDATE deliveries SET status = ?, personal_message = NULL WHERE card_id = ?",
                    (DeliveryStatus.EXPIRED.value, card_id),
                ),
                (
                    "UPDATE cards SET status = ?, front_text = '', inside_message = '', signature = '',"
                    " front_media_id = NULL, inside_media_id = NULL, voice_media_id = NULL, music = NULL"
                    " WHERE id = ?",
                    (CardStatus.EXPIRED.value, card_id),
                ),
            ])
        return len(rows)

    async def _delete_stale_guest_drafts(self, before: str) -> int:
        where = (
            "owner_key LIKE 'guest:%' AND status = ? AND updated_date < ?"
            " AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.card_id = cards.id)"
        )
        row = await self.db.fetch_one(f"SELECT COUNT(*) AS n FROM cards WHERE {where}", (CardStatus.DRAFT.value, before))
        await self.db.execute(f"DELETE FROM cards WHERE {where}", (CardStatus.DRAFT.value, before))
        return int(row["n"]) if row else 0

    async def _delete_orphan_uploads(self, before: str) -> int:
        """Uploads no card uses any more: a guest's after the draft window, anyone's once their card expired."""
        rows = await self.db.fetch_all(
            "SELECT id, file_key FROM media_assets m WHERE m.created_date < ?"
            " AND (m.owner_key LIKE 'guest:%' OR EXISTS (SELECT 1 FROM cards c WHERE c.owner_key = m.owner_key"
            " AND c.status = ?))"
            " AND NOT EXISTS (SELECT 1 FROM cards c WHERE m.id IN (c.front_media_id, c.inside_media_id, c.voice_media_id))",
            (before, CardStatus.EXPIRED.value),
        )
        if rows:
            await self.db.batch([("DELETE FROM media_assets WHERE id = ?", (row["id"],)) for row in rows])
            for row in rows:
                await self.files.delete(row["file_key"])
        return len(rows)


def build_retention(connection: HTTPConnection) -> RetentionService:
    return RetentionService(get_database(connection), get_file_store(connection))
