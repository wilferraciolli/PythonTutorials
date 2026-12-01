from datetime import datetime
from typing import Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from links.models import ClickModel, CountModel

# The columns a breakdown may group by. Never put a caller's value in SQL.
_BREAKDOWN_COLUMNS = {
    "country": "COALESCE(country, 'unknown')",
    "referrer_host": "COALESCE(referrer_host, 'direct')",
    "device": "device",
    "day": "substr(clicked_date, 1, 10)",
}


class ClickRepository:
    """SQL for the `clicks` table: one row per redirect, read back as counts."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def record(self, click: ClickModel) -> None:
        """
        Saves the click and bumps its link's counters in one batch, so the
        all-time `click_count` and the click rows never disagree.
        """
        clicked = to_db_datetime(click.clicked_date)
        await self.db.batch([
            (
                "INSERT INTO clicks (id, link_id, clicked_date, country, referrer_host, device) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (click.id, click.link_id, clicked, click.country, click.referrer_host, click.device.value),
            ),
            (
                "UPDATE links SET click_count = click_count + 1, last_clicked_date = ? WHERE id = ?",
                (clicked, click.link_id),
            ),
        ])

    async def count_by(
            self,
            link_id: str,
            column: str,
            since: datetime,
            limit: Optional[int] = None,
    ) -> list[CountModel]:
        expression = _BREAKDOWN_COLUMNS[column]
        order = "value" if column == "day" else "clicks DESC, value"
        sql = (
            f"SELECT {expression} AS value, COUNT(*) AS clicks FROM clicks "
            f"WHERE link_id = ? AND clicked_date >= ? GROUP BY value ORDER BY {order}"
        )
        params: tuple = (link_id, to_db_datetime(since))
        if limit is not None:
            sql += " LIMIT ?"
            params += (limit,)
        rows = await self.db.fetch_all(sql, params)
        return [CountModel(**row) for row in rows]
