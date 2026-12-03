from typing import Annotated, Optional
from urllib.parse import urlsplit

from pydantic import AfterValidator, BaseModel, Field
from wiltech_labs_rest import ApiResponse, FieldMetadata, LinkedResource, NoMetadata, UtcTimestamp

from monitors.enums import HttpMethod, MonitorKind, MonitorStatus


def _web_url(value: Optional[str]) -> Optional[str]:
    if value is None:
        return value
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("must be an absolute http:// or https:// URL")
    return value


class MonitorRequest(BaseModel):
    """Body of `POST /monitors` and `PUT /monitors/{id}`, and the `_data` of `GET /monitors/template`."""
    name: str = Field(min_length=1, max_length=100)
    kind: MonitorKind = MonitorKind.HTTP
    url: Annotated[Optional[str], Field(None, max_length=2048), AfterValidator(_web_url)] = None
    method: HttpMethod = HttpMethod.GET
    expected_statuses: Optional[list[Annotated[int, Field(ge=100, le=599)]]] = Field(
        None, max_length=10, description="Any 2xx or 3xx when left out")
    keyword: Optional[str] = Field(None, max_length=200, description="The response body must contain it")
    timeout_seconds: int = Field(10, ge=1, le=30)
    interval_minutes: int = Field(5, ge=1, le=1440, description="HTTP: how often to check. HEARTBEAT: how often the job pings")
    grace_minutes: int = Field(5, ge=0, le=1440, description="HEARTBEAT: extra time before a late ping counts as DOWN")
    failure_threshold: int = Field(2, ge=1, le=10, description="HTTP: failed checks in a row before DOWN")
    public: bool = Field(False, description="Show on the public status page")
    enabled: bool = True


class UptimeDTO(BaseModel):
    checks: int
    uptime_percent: Optional[float] = None
    avg_latency_ms: Optional[int] = None


class MonitorDTO(LinkedResource):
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
    ping_url: Optional[str] = Field(None, description="HEARTBEAT: what the job calls. Keep it secret.")
    status: MonitorStatus
    consecutive_failures: int
    last_checked_date: Optional[UtcTimestamp] = None
    last_change_date: Optional[UtcTimestamp] = None
    last_ping_date: Optional[UtcTimestamp] = None
    uptime_24h: Optional[UptimeDTO] = None
    created_date: UtcTimestamp


class CheckDTO(BaseModel):
    checked_date: UtcTimestamp
    status: MonitorStatus
    http_status: Optional[int] = None
    latency_ms: Optional[int] = None
    error: Optional[str] = None


class RunDTO(BaseModel):
    checked: int
    up: int
    down: int
    alerts: int
    skipped_not_due: int


class StatusEntryDTO(BaseModel):
    name: str
    status: MonitorStatus
    uptime_24h: Optional[float] = None
    last_change_date: Optional[UtcTimestamp] = None


class MonitorMetadata(BaseModel):
    name: FieldMetadata
    kind: FieldMetadata
    method: FieldMetadata
    timeout_seconds: FieldMetadata
    interval_minutes: FieldMetadata
    grace_minutes: FieldMetadata
    failure_threshold: FieldMetadata


MonitorResponse = ApiResponse[MonitorDTO, MonitorMetadata]
MonitorListResponse = ApiResponse[list[MonitorDTO], MonitorMetadata]
MonitorTemplateResponse = ApiResponse[MonitorRequest, MonitorMetadata]
CheckListResponse = ApiResponse[list[CheckDTO], NoMetadata]
RunResponse = ApiResponse[RunDTO, NoMetadata]
StatusResponse = ApiResponse[list[StatusEntryDTO], NoMetadata]
