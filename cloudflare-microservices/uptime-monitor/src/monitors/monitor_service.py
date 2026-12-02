import asyncio
import logging
import secrets
from datetime import datetime, timedelta
from typing import Optional
from uuid import uuid4

from wiltech_labs_core import InvalidInputError, NotFoundError
from wiltech_labs_rest import API_PREFIX, FieldMetadata, Link, NoMetadata, choice_field, utc_now

from monitors.enums import HttpMethod, MonitorKind, MonitorStatus
from monitors.models import CheckModel, MonitorModel
from monitors.monitor_repository import MonitorRepository
from monitors.notifier import Notifier
from monitors.prober import Prober, ProbeResult
from monitors.schemas import (
    CheckDTO, CheckListResponse, MonitorDTO, MonitorListResponse, MonitorMetadata, MonitorRequest, MonitorResponse,
    MonitorTemplateResponse, RunDTO, RunResponse, StatusEntryDTO, StatusResponse, UptimeDTO,
)

logger = logging.getLogger(__name__)

MONITORS_URL = f"{API_PREFIX}/monitors"
# The free plan allows 50 outgoing requests per Worker invocation; leave room for alerts.
MAX_CHECKS_PER_RUN = 40
# A Worker opens at most 6 connections at once.
CONCURRENCY = 6
# The cron fires every minute, give or take; a check due in 30s counts as due now.
DUE_SLACK = timedelta(seconds=30)
CHECK_RETENTION = timedelta(days=30)


class MonitorService:
    def __init__(self, repository: MonitorRepository, prober: Prober, notifier: Notifier, base_url: str) -> None:
        self.repository = repository
        self.prober = prober
        self.notifier = notifier
        self.base_url = base_url.rstrip("/")

    # --- Managing monitors ---------------------------------------------------

    @staticmethod
    def _check_kind(request: MonitorRequest) -> None:
        if request.kind == MonitorKind.HTTP and not request.url:
            raise InvalidInputError("An HTTP monitor needs a url.")
        if request.kind == MonitorKind.HEARTBEAT and request.url:
            raise InvalidInputError("A HEARTBEAT monitor has no url: the job calls its ping_url instead.")

    async def create(self, request: MonitorRequest) -> MonitorDTO:
        self._check_kind(request)
        now = utc_now()
        monitor = MonitorModel(
            id=str(uuid4()), **request.model_dump(), status=MonitorStatus.PENDING, consecutive_failures=0,
            ping_token=self._new_token() if request.kind == MonitorKind.HEARTBEAT else None, created_date=now,
        )
        return await self.to_dto(await self.repository.save(monitor))

    async def update(self, monitor_id: str, request: MonitorRequest) -> MonitorDTO:
        current = await self._get_or_raise(monitor_id)
        self._check_kind(request)
        changes = request.model_dump()
        # What is being watched changed: earlier results no longer say anything about it.
        reset = (request.kind != current.kind or request.url != current.url)
        token = current.ping_token if request.kind == MonitorKind.HEARTBEAT else None
        if request.kind == MonitorKind.HEARTBEAT and token is None:
            token = self._new_token()
        monitor = current.model_copy(update={
            **changes, "ping_token": token,
            **({"status": MonitorStatus.PENDING, "consecutive_failures": 0, "last_change_date": None,
                "last_ping_date": None} if reset else {}),
        })
        return await self.to_dto(await self.repository.save(monitor))

    async def delete(self, monitor_id: str) -> None:
        await self._get_or_raise(monitor_id)
        await self.repository.delete(monitor_id)

    async def get(self, monitor_id: str) -> MonitorDTO:
        return await self.to_dto(await self._get_or_raise(monitor_id), with_uptime=True)

    async def list(self) -> list[MonitorDTO]:
        return [await self.to_dto(monitor) for monitor in await self.repository.list_all()]

    async def checks(self, monitor_id: str, limit: int) -> list[CheckDTO]:
        await self._get_or_raise(monitor_id)
        return [CheckDTO(**check.model_dump(exclude={"id", "monitor_id"}))
                for check in await self.repository.list_checks(monitor_id, limit)]

    # --- Running checks (cron or POST /runs) ---------------------------------

    async def run(self, now: Optional[datetime] = None) -> RunDTO:
        now = now or utc_now()
        enabled = await self.repository.list_enabled()
        http_due = [m for m in enabled if m.kind == MonitorKind.HTTP and self._is_due(m, now)]
        skipped = sum(1 for m in enabled if m.kind == MonitorKind.HTTP) - len(http_due)
        if len(http_due) > MAX_CHECKS_PER_RUN:
            logger.warning("%s monitors due, checking the %s waiting longest", len(http_due), MAX_CHECKS_PER_RUN)
            skipped += len(http_due) - MAX_CHECKS_PER_RUN
            http_due = http_due[:MAX_CHECKS_PER_RUN]  # list_enabled is oldest-checked first

        limit = asyncio.Semaphore(CONCURRENCY)

        async def probe(monitor: MonitorModel) -> ProbeResult:
            async with limit:
                return await self.prober.probe(monitor)

        results = await asyncio.gather(*(probe(monitor) for monitor in http_due))
        summary = {"checked": 0, "up": 0, "down": 0, "alerts": 0}
        for monitor, result in zip(http_due, results):
            alerted = await self._apply_http_result(monitor, result, now)
            summary["checked"] += 1
            summary["up" if result.status == MonitorStatus.UP else "down"] += 1
            summary["alerts"] += alerted

        for monitor in (m for m in enabled if m.kind == MonitorKind.HEARTBEAT):
            if monitor.status != MonitorStatus.DOWN and now > self._ping_deadline(monitor):
                summary["alerts"] += await self._change(monitor, MonitorStatus.DOWN, now, CheckModel(
                    id=str(uuid4()), monitor_id=monitor.id, checked_date=now, status=MonitorStatus.DOWN,
                    error=f"No ping for {self._minutes_since(monitor.last_ping_date or monitor.created_date, now)} minutes"))
                summary["down"] += 1

        await self.repository.delete_checks_before(now - CHECK_RETENTION)
        return RunDTO(**summary, skipped_not_due=skipped)

    async def ping(self, token: str) -> str:
        """A heartbeat from a job. Unknown tokens are 404, so they can't be told apart from deleted ones."""
        monitor = await self.repository.get_by_ping_token(token)
        if monitor is None or not monitor.enabled:
            raise NotFoundError("Unknown ping URL.")
        now = utc_now()
        check = CheckModel(id=str(uuid4()), monitor_id=monitor.id, checked_date=now, status=MonitorStatus.UP)
        monitor = monitor.model_copy(update={"last_ping_date": now, "last_checked_date": now})
        if monitor.status != MonitorStatus.UP:
            await self._change(monitor, MonitorStatus.UP, now, check)
        else:
            await self.repository.record_check(check, monitor)
        return monitor.name

    # --- State machine -------------------------------------------------------

    async def _apply_http_result(self, monitor: MonitorModel, result: ProbeResult, now: datetime) -> int:
        check = CheckModel(id=str(uuid4()), monitor_id=monitor.id, checked_date=now, status=result.status,
                           http_status=result.http_status, latency_ms=result.latency_ms, error=result.error)
        if result.status == MonitorStatus.UP:
            monitor = monitor.model_copy(update={"consecutive_failures": 0, "last_checked_date": now})
            if monitor.status != MonitorStatus.UP:
                return await self._change(monitor, MonitorStatus.UP, now, check)
        else:
            failures = monitor.consecutive_failures + 1
            monitor = monitor.model_copy(update={"consecutive_failures": failures, "last_checked_date": now})
            # One failed check can be a blip; only `failure_threshold` in a row is an outage.
            if monitor.status != MonitorStatus.DOWN and failures >= monitor.failure_threshold:
                return await self._change(monitor, MonitorStatus.DOWN, now, check)
        await self.repository.record_check(check, monitor)
        return 0

    async def _change(self, monitor: MonitorModel, status: MonitorStatus, now: datetime, check: CheckModel) -> int:
        """Saves a status change and alerts. PENDING -> UP is the first good check: no alert."""
        previous, since = monitor.status, monitor.last_change_date or monitor.created_date
        monitor = monitor.model_copy(update={"status": status, "last_change_date": now, "last_checked_date": now})
        await self.repository.record_check(check, monitor)
        if previous == MonitorStatus.PENDING and status == MonitorStatus.UP:
            return 0

        target = monitor.url or "heartbeat"
        if status == MonitorStatus.DOWN:
            title, priority = f"🔴 {monitor.name} is DOWN", "HIGH"
            message = f"{check.error or 'Check failed'}\n{target}"
        else:
            title, priority = f"✅ {monitor.name} is back UP", "NORMAL"
            message = f"It was down for {self._minutes_since(since, now)} minutes.\n{target}"
        # One key per transition: a retry of this alert is suppressed, a new outage isn't.
        dedupe_key = f"uptime:{monitor.id}:{status.value}:{now.isoformat()}"
        sent = await self.notifier.notify(title, message, priority, dedupe_key, monitor.url)
        return 1 if sent else 0

    # --- Rules ---------------------------------------------------------------

    @staticmethod
    def _is_due(monitor: MonitorModel, now: datetime) -> bool:
        if monitor.last_checked_date is None:
            return True
        return now - monitor.last_checked_date >= timedelta(minutes=monitor.interval_minutes) - DUE_SLACK

    @staticmethod
    def _ping_deadline(monitor: MonitorModel) -> datetime:
        start = monitor.last_ping_date or monitor.created_date
        return start + timedelta(minutes=monitor.interval_minutes + monitor.grace_minutes)

    @staticmethod
    def _minutes_since(start: datetime, now: datetime) -> int:
        return max(int((now - start).total_seconds() // 60), 0)

    @staticmethod
    def _new_token() -> str:
        return secrets.token_urlsafe(24)

    async def _get_or_raise(self, monitor_id: str) -> MonitorModel:
        monitor = await self.repository.get_by_id(monitor_id)
        if monitor is None:
            raise NotFoundError("Monitor not found.")
        return monitor

    # --- Shaping -------------------------------------------------------------

    async def _uptime(self, monitor: MonitorModel) -> UptimeDTO:
        stats = await self.repository.uptime_since(monitor.id, utc_now() - timedelta(hours=24))
        return UptimeDTO(
            checks=stats.total,
            uptime_percent=round(100 * stats.up / stats.total, 2) if stats.total else None,
            avg_latency_ms=int(stats.avg_latency_ms) if stats.avg_latency_ms is not None else None,
        )

    async def to_dto(self, monitor: MonitorModel, with_uptime: bool = False) -> MonitorDTO:
        url = f"{MONITORS_URL}/{monitor.id}"
        return MonitorDTO(
            **monitor.model_dump(exclude={"ping_token"}),
            ping_url=f"{self.base_url}/ping/{monitor.ping_token}" if monitor.ping_token else None,
            uptime_24h=await self._uptime(monitor) if with_uptime else None,
            links={
                "self": Link(href=url, method="GET"),
                "updateMonitor": Link(href=url, method="PUT"),
                "deleteMonitor": Link(href=url, method="DELETE"),
                "checks": Link(href=f"{url}/checks", method="GET"),
            },
        )

    @staticmethod
    def build_metadata() -> MonitorMetadata:
        return MonitorMetadata(
            name=FieldMetadata(mandatory=True, maxLength=100),
            kind=choice_field(MonitorKind),
            method=choice_field(HttpMethod),
            timeout_seconds=FieldMetadata(min=1, max=30, default=10),
            interval_minutes=FieldMetadata(min=1, max=1440, default=5),
            grace_minutes=FieldMetadata(min=0, max=1440, default=5),
            failure_threshold=FieldMetadata(min=1, max=10, default=2),
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {"createMonitor": Link(href=MONITORS_URL, method="POST"),
                "monitorTemplate": Link(href=f"{MONITORS_URL}/template", method="GET"),
                "runChecks": Link(href=f"{API_PREFIX}/runs", method="POST"),
                "statusPage": Link(href=f"{API_PREFIX}/status", method="GET")}

    def build_response(self, dto: MonitorDTO) -> MonitorResponse:
        return MonitorResponse.of("monitor", dto, self.build_metadata())

    def build_list_response(self, dtos: list[MonitorDTO]) -> MonitorListResponse:
        return MonitorListResponse.of("monitors", dtos, self.build_metadata(), meta_links=self.build_meta_links())

    def build_template_response(self) -> MonitorTemplateResponse:
        template = MonitorRequest.model_construct(**{
            name: field.get_default(call_default_factory=True) for name, field in MonitorRequest.model_fields.items()
        } | {"name": ""})
        return MonitorTemplateResponse.of("monitor", template, self.build_metadata(), meta_links=self.build_meta_links())

    @staticmethod
    def build_checks_response(checks: list[CheckDTO]) -> CheckListResponse:
        return CheckListResponse.of("checks", checks, NoMetadata())

    @staticmethod
    def build_run_response(run: RunDTO) -> RunResponse:
        return RunResponse.of("run", run, NoMetadata())

    async def build_status_response(self) -> StatusResponse:
        entries = []
        for monitor in await self.repository.list_all(public_only=True):
            uptime = await self._uptime(monitor)
            entries.append(StatusEntryDTO(name=monitor.name, status=monitor.status,
                                          uptime_24h=uptime.uptime_percent, last_change_date=monitor.last_change_date))
        return StatusResponse.of("status", entries, NoMetadata())
