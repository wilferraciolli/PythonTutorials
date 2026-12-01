from datetime import datetime
from typing import Any, Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from links.models import LinkModel


class LinkRepository:
    """SQL for the `links` table."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(
            self,
            link_id: str,
            code: str,
            url: str,
            title: Optional[str],
            owner_key_id: str,
            expires_date: Optional[datetime],
            created_date: datetime,
    ) -> LinkModel:
        """Raises UniqueConstraintError when `code` is taken."""
        await self.db.execute(
            "INSERT INTO links (id, code, url, title, owner_key_id, click_count, expires_date, created_date) "
            "VALUES (?, ?, ?, ?, ?, 0, ?, ?)",
            (
                link_id, code, url, title, owner_key_id,
                to_db_datetime(expires_date) if expires_date else None,
                to_db_datetime(created_date),
            ),
        )
        link = await self.get_by_id(link_id)
        assert link is not None
        return link

    async def get_by_id(self, link_id: str) -> Optional[LinkModel]:
        return self._to_model(await self.db.fetch_one("SELECT * FROM links WHERE id = ?", (link_id,)))

    async def get_by_code(self, code: str) -> Optional[LinkModel]:
        return self._to_model(await self.db.fetch_one("SELECT * FROM links WHERE code = ?", (code,)))

    async def list_by_owner(self, owner_key_id: str, limit: int, offset: int) -> list[LinkModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM links WHERE owner_key_id = ? ORDER BY created_date DESC, id LIMIT ? OFFSET ?",
            (owner_key_id, limit, offset),
        )
        return [self._to_model(row) for row in rows]

    async def update(
            self,
            link_id: str,
            url: str,
            title: Optional[str],
            expires_date: Optional[datetime],
    ) -> LinkModel:
        await self.db.execute(
            "UPDATE links SET url = ?, title = ?, expires_date = ? WHERE id = ?",
            (url, title, to_db_datetime(expires_date) if expires_date else None, link_id),
        )
        link = await self.get_by_id(link_id)
        assert link is not None
        return link

    async def delete(self, link_id: str) -> None:
        # Clicks go too (ON DELETE CASCADE), but D1 only enforces foreign keys
        # when asked, so delete them explicitly in the same batch.
        await self.db.batch([
            ("DELETE FROM clicks WHERE link_id = ?", (link_id,)),
            ("DELETE FROM links WHERE id = ?", (link_id,)),
        ])

    @staticmethod
    def _to_model(row: Optional[dict[str, Any]]) -> Optional[LinkModel]:
        return LinkModel(**row) if row else None
