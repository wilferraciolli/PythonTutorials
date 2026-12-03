from datetime import datetime
from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from conversions.enums import Converter
from conversions.models import ConversionCacheModel


class ConversionCacheRepository:
    """SQL for the `conversion_cache` table."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, cache_key: str) -> Optional[ConversionCacheModel]:
        row = await self.db.fetch_one("SELECT * FROM conversion_cache WHERE cache_key = ?", (cache_key,))
        return ConversionCacheModel(**row) if row else None

    async def put(self, cache_key: str, converter: Converter, markdown: str, tokens: Optional[int],
                  created_date: datetime) -> None:
        await self.db.execute(
            "INSERT OR IGNORE INTO conversion_cache (cache_key, converter, markdown, tokens, created_date) "
            "VALUES (?, ?, ?, ?, ?)",
            (cache_key, converter.value, markdown, tokens, to_db_datetime(created_date)),
        )
