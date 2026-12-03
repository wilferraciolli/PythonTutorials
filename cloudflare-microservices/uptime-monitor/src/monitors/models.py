from typing import Optional

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from monitors.enums import HttpMethod, MonitorKind, MonitorStatus


class MonitorModel(BaseModel):
    """A `monitors` row."""
    id: str
    name: str
    kind: MonitorKind
    url: Optional[str] = None
    method: HttpMethod
    expected_statuses: Optional[list[int]] = None
    keyword: Optional[str] = None
    timeout_seconds: int
    interval_minutes: int
    grace_minutes: int
    failure_threshold: int
    public: bool
    enabled: bool
    ping_token: Optional[str] = None
    status: MonitorStatus
    consecutive_failures: int
    last_checked_date: Optional[UtcDateTime] = None
    last_change_date: Optional[UtcDateTime] = None
    last_ping_date: Optional[UtcDateTime] = None
    created_date: UtcDateTime

    @field_validator("expected_statuses", mode="before")
    @classmethod
    def from_csv(cls, value):
        if isinstance(value, str):
            return [int(code) for code in value.split(",") if code.strip()]
        return value


class CheckModel(BaseModel):
    """A `checks` row."""
    id: str
    monitor_id: str
    checked_date: UtcDateTime
    status: MonitorStatus
    http_status: Optional[int] = None
    latency_ms: Optional[int] = None
    error: Optional[str] = None


class UptimeModel(BaseModel):
    """Aggregates over a window of checks."""
    total: int
    up: int
    avg_latency_ms: Optional[float] = None
