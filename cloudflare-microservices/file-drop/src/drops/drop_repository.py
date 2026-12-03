from datetime import datetime
from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from drops.models import DropModel

_COLUMNS = ("id", "token", "kind", "filename", "content_type", "size_bytes", "sha256", "password_hash",
            "burn_after_reading", "max_downloads", "download_count", "expires_date", "owner_key_id", "created_date")


class DropRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(self, drop: DropModel) -> DropModel:
        values = []
        for column in _COLUMNS:
            value = getattr(drop, column)
            if isinstance(value, datetime):
                value = to_db_datetime(value)
            elif isinstance(value, bool):
                value = int(value)
            elif hasattr(value, "value"):
                value = value.value
            values.append(value)
        await self.db.execute(
            f"INSERT INTO drops ({', '.join(_COLUMNS)}) VALUES ({', '.join('?' * len(_COLUMNS))})", tuple(values))
        return drop

    async def get_by_token(self, token: str) -> Optional[DropModel]:
        row = await self.db.fetch_one("SELECT * FROM drops WHERE token = ?", (token,))
        return DropModel(**row) if row else None

    async def get_by_id(self, drop_id: str) -> Optional[DropModel]:
        row = await self.db.fetch_one("SELECT * FROM drops WHERE id = ?", (drop_id,))
        return DropModel(**row) if row else None

    async def list_by_owner(self, owner_key_id: str) -> list[DropModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM drops WHERE owner_key_id = ? ORDER BY created_date DESC, id", (owner_key_id,))
        return [DropModel(**row) for row in rows]

    async def claim_download(self, drop_id: str, now: datetime) -> Optional[int]:
        """
        Count one download, only if the drop still allows it, in a single statement:
        two people opening a burn-after-reading link at once can't both get it.
        Returns the new count, or None when the download isn't allowed.
        """
        row = await self.db.execute_returning(
            "UPDATE drops SET download_count = download_count + 1 "
            "WHERE id = ? AND expires_date > ? "
            "AND (max_downloads IS NULL OR download_count < max_downloads) "
            "AND (burn_after_reading = 0 OR download_count = 0) "
            "RETURNING download_count",
            (drop_id, to_db_datetime(now)))
        return row["download_count"] if row else None

    async def delete(self, drop_id: str) -> None:
        await self.db.execute("DELETE FROM drops WHERE id = ?", (drop_id,))

    async def expired_or_used_up(self, now: datetime, limit: int) -> list[DropModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM drops WHERE expires_date <= ? "
            "OR (max_downloads IS NOT NULL AND download_count >= max_downloads) "
            "OR (burn_after_reading = 1 AND download_count > 0) LIMIT ?",
            (to_db_datetime(now), limit))
        return [DropModel(**row) for row in rows]
