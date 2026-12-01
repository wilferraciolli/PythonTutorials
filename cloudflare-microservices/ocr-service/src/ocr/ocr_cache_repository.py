from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from ocr.models import OcrCacheModel


class OcrCacheRepository:
    """SQL for the `ocr_cache` table."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, cache_key: str) -> Optional[OcrCacheModel]:
        row = await self.db.fetch_one("SELECT * FROM ocr_cache WHERE cache_key = ?", (cache_key,))
        return OcrCacheModel(**row) if row else None

    async def put(self, model: OcrCacheModel) -> None:
        await self.db.execute(
            "INSERT OR IGNORE INTO ocr_cache (cache_key, result_id, provider, model, pages, created_date) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (model.cache_key, model.result_id, model.provider.value, model.model, model.pages,
             to_db_datetime(model.created_date)),
        )
