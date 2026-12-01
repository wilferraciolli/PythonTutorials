from datetime import datetime
from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime


class TranscriptionCacheRepository:
    """SQL for the `transcription_cache` table. Stores the result JSON only."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, cache_key: str) -> Optional[str]:
        row = await self.db.fetch_one("SELECT result FROM transcription_cache WHERE cache_key = ?", (cache_key,))
        return row["result"] if row else None

    async def put(self, cache_key: str, result: str, created_date: datetime) -> None:
        await self.db.execute(
            "INSERT OR IGNORE INTO transcription_cache (cache_key, result, created_date) VALUES (?, ?, ?)",
            (cache_key, result, to_db_datetime(created_date)),
        )
