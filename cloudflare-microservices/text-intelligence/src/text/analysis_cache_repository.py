from datetime import datetime
from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from text.enums import Operation
from text.models import AnalysisCacheModel


class AnalysisCacheRepository:
    """SQL for the `analysis_cache` table."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, cache_key: str) -> Optional[AnalysisCacheModel]:
        row = await self.db.fetch_one("SELECT * FROM analysis_cache WHERE cache_key = ?", (cache_key,))
        return AnalysisCacheModel(**row) if row else None

    async def put(self, cache_key: str, operation: Operation, result: str, created_date: datetime) -> None:
        # OR IGNORE: two identical requests at once both miss, both ask the LLM,
        # and the second insert is simply dropped.
        await self.db.execute(
            "INSERT OR IGNORE INTO analysis_cache (cache_key, operation, result, created_date) VALUES (?, ?, ?, ?)",
            (cache_key, operation.value, result, to_db_datetime(created_date)),
        )
