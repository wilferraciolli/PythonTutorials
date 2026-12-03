from datetime import datetime
from typing import Any, Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from monitors.enums import MonitorStatus
from monitors.models import CheckModel, MonitorModel, UptimeModel

_COLUMNS = ("id", "name", "kind", "url", "method", "expected_statuses", "keyword", "timeout_seconds",
            "interval_minutes", "grace_minutes", "failure_threshold", "public", "enabled", "ping_token", "status",
            "consecutive_failures", "last_checked_date", "last_change_date", "last_ping_date", "created_date")

# An upsert, not INSERT OR REPLACE: REPLACE deletes the old row first, and with
# foreign keys on that would cascade and wipe the monitor's check history.
_UPSERT = (
    f"INSERT INTO monitors ({', '.join(_COLUMNS)}) VALUES ({', '.join('?' * len(_COLUMNS))}) "
    f"ON CONFLICT(id) DO UPDATE SET {', '.join(f'{c} = excluded.{c}' for c in _COLUMNS if c != 'id')}"
)


def _db(value: Any) -> Any:
    if isinstance(value, datetime):
        return to_db_datetime(value)
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, list):
        return ",".join(str(item) for item in value)
    if hasattr(value, "value"):  # an Enum
        return value.value
    return value


class MonitorRepository:
    """SQL for `monitors` and `checks`."""

    def __init__(self, db: Database) -> None:
        self.db = db

    # --- monitors ------------------------------------------------------------

    async def save(self, monitor: MonitorModel) -> MonitorModel:
        """Insert or replace the whole row (the service owns every field)."""
        values = [_db(getattr(monitor, column)) for column in _COLUMNS]
        await self.db.execute(
            _UPSERT, tuple(values),
        )
        return monitor

    async def get_by_id(self, monitor_id: str) -> Optional[MonitorModel]:
        return self._monitor(await self.db.fetch_one("SELECT * FROM monitors WHERE id = ?", (monitor_id,)))

    async def get_by_ping_token(self, token: str) -> Optional[MonitorModel]:
        return self._monitor(await self.db.fetch_one("SELECT * FROM monitors WHERE ping_token = ?", (token,)))

    async def list_all(self, public_only: bool = False) -> list[MonitorModel]:
        sql = "SELECT * FROM monitors" + (" WHERE public = 1 AND enabled = 1" if public_only else "") + " ORDER BY name"
        return [self._monitor(row) for row in await self.db.fetch_all(sql)]

    async def list_enabled(self) -> list[MonitorModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM monitors WHERE enabled = 1 ORDER BY COALESCE(last_checked_date, '') , created_date")
        return [self._monitor(row) for row in rows]

    async def delete(self, monitor_id: str) -> None:
        await self.db.batch([
            ("DELETE FROM checks WHERE monitor_id = ?", (monitor_id,)),
            ("DELETE FROM monitors WHERE id = ?", (monitor_id,)),
        ])

    # --- checks --------------------------------------------------------------

    async def record_check(self, check: CheckModel, monitor: MonitorModel) -> None:
        """The check row and the monitor's new state, together."""
        values = [_db(getattr(monitor, column)) for column in _COLUMNS]
        await self.db.batch([
            ("INSERT INTO checks (id, monitor_id, checked_date, status, http_status, latency_ms, error) "
             "VALUES (?, ?, ?, ?, ?, ?, ?)",
             (check.id, check.monitor_id, to_db_datetime(check.checked_date), check.status.value,
              check.http_status, check.latency_ms, check.error)),
            (_UPSERT, tuple(values)),
        ])

    async def list_checks(self, monitor_id: str, limit: int) -> list[CheckModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM checks WHERE monitor_id = ? ORDER BY checked_date DESC, id LIMIT ?", (monitor_id, limit))
        return [CheckModel(**row) for row in rows]

    async def uptime_since(self, monitor_id: str, since: datetime) -> UptimeModel:
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS total, "
            "COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS up, "
            "AVG(latency_ms) AS avg_latency_ms "
            "FROM checks WHERE monitor_id = ? AND checked_date >= ?",
            (MonitorStatus.UP.value, monitor_id, to_db_datetime(since)),
        )
        return UptimeModel(**row)

    async def delete_checks_before(self, before: datetime) -> None:
        await self.db.execute("DELETE FROM checks WHERE checked_date < ?", (to_db_datetime(before),))

    @staticmethod
    def _monitor(row: Optional[dict[str, Any]]) -> Optional[MonitorModel]:
        return MonitorModel(**row) if row else None
