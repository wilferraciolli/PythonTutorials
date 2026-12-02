from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from media.media_types import MediaStatus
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
            "SELECT * FROM media_assets WHERE owner_key = ? AND status = ? ORDER BY created_date DESC",
            (owner_key, MediaStatus.ACTIVE.value),
        )
        return [MediaAssetModel(**row) for row in rows]

    async def is_in_use(self, media_id: str) -> bool:
        row = await self.db.fetch_one(
            "SELECT 1 AS used FROM cards WHERE ? IN (front_media_id, inside_media_id, voice_media_id) LIMIT 1",
            (media_id,),
        )
        return row is not None

    async def get_recent(self, limit: int) -> list[MediaAssetModel]:
        rows = await self.db.fetch_all("SELECT * FROM media_assets ORDER BY created_date DESC LIMIT ?", (limit,))
        return [MediaAssetModel(**row) for row in rows]

    async def count_since(self, owner_key: str, since: str) -> int:
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS n FROM media_assets WHERE owner_key = ? AND created_date >= ?",
            (owner_key, since),
        )
        return int(row["n"]) if row else 0

    async def set_status(self, media_id: str, status: MediaStatus) -> None:
        await self.db.execute("UPDATE media_assets SET status = ? WHERE id = ?", (status.value, media_id))

    async def delete_unused(self, owner_key: str) -> list[MediaAssetModel]:
        """Delete this owner's uploads that no card uses; returns them so their files can go too."""
        rows = await self.db.fetch_all(
            "SELECT * FROM media_assets m WHERE m.owner_key = ? AND NOT EXISTS ("
            " SELECT 1 FROM cards c WHERE m.id IN (c.front_media_id, c.inside_media_id, c.voice_media_id))",
            (owner_key,),
        )
        models = [MediaAssetModel(**row) for row in rows]
        if models:
            await self.db.batch([("DELETE FROM media_assets WHERE id = ?", (model.id,)) for model in models])
        return models

    async def delete(self, media_id: str) -> None:
        await self.db.execute("DELETE FROM media_assets WHERE id = ?", (media_id,))
