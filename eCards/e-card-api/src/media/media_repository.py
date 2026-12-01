from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from media.models import MediaAssetModel


class MediaRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(self, model: MediaAssetModel) -> MediaAssetModel:
        await self.db.execute(
            "INSERT INTO media_assets (id, owner_key, kind, content_type, size, file_key, original_name, created_date)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                model.id,
                model.owner_key,
                model.kind.value,
                model.content_type,
                model.size,
                model.file_key,
                model.original_name,
                to_db_datetime(model.created_date),
            ),
        )
        return model

    async def get_by_id(self, media_id: str) -> Optional[MediaAssetModel]:
        row = await self.db.fetch_one("SELECT * FROM media_assets WHERE id = ?", (media_id,))
        return MediaAssetModel(**row) if row else None

    async def get_by_ids(self, media_ids: list[str]) -> dict[str, MediaAssetModel]:
        ids = [media_id for media_id in dict.fromkeys(media_ids) if media_id]
        if not ids:
            return {}
        placeholders = ", ".join("?" for _ in ids)
        rows = await self.db.fetch_all(f"SELECT * FROM media_assets WHERE id IN ({placeholders})", tuple(ids))
        return {row["id"]: MediaAssetModel(**row) for row in rows}

    async def get_by_owner(self, owner_key: str) -> list[MediaAssetModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM media_assets WHERE owner_key = ? ORDER BY created_date DESC",
            (owner_key,),
        )
        return [MediaAssetModel(**row) for row in rows]

    async def is_in_use(self, media_id: str) -> bool:
        row = await self.db.fetch_one(
            "SELECT 1 AS used FROM cards WHERE front_media_id = ? OR inside_media_id = ? LIMIT 1",
            (media_id, media_id),
        )
        return row is not None

    async def delete(self, media_id: str) -> None:
        await self.db.execute("DELETE FROM media_assets WHERE id = ?", (media_id,))
