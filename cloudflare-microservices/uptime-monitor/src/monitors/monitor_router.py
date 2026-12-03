from fastapi import APIRouter, Depends, Query, Request, Response
from wiltech_labs_auth import require_api_key

from monitors.factory import build_monitor_service
from monitors.monitor_service import MonitorService
from monitors.schemas import (
    CheckListResponse, MonitorListResponse, MonitorRequest, MonitorResponse, MonitorTemplateResponse, RunResponse,
    StatusResponse,
)

SCOPE_READ, SCOPE_WRITE, SCOPE_RUN = "monitors:read", "monitors:write", "monitors:run"

router = APIRouter(tags=["monitors"])


def get_monitor_service(request: Request) -> MonitorService:
    return build_monitor_service(request, str(request.base_url))


@router.post("/monitors", status_code=201, dependencies=[Depends(require_api_key(SCOPE_WRITE))])
async def create_monitor(body: MonitorRequest, service: MonitorService = Depends(get_monitor_service)) -> MonitorResponse:
    return service.build_response(await service.create(body))


@router.get("/monitors", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def list_monitors(service: MonitorService = Depends(get_monitor_service)) -> MonitorListResponse:
    return service.build_list_response(await service.list())


@router.get("/monitors/template", dependencies=[Depends(require_api_key(SCOPE_WRITE))])
async def get_monitor_template(service: MonitorService = Depends(get_monitor_service)) -> MonitorTemplateResponse:
    return service.build_template_response()


@router.get("/monitors/{monitor_id}", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def get_monitor(monitor_id: str, service: MonitorService = Depends(get_monitor_service)) -> MonitorResponse:
    """The monitor plus its last 24 hours: uptime percentage and average latency."""
    return service.build_response(await service.get(monitor_id))


@router.put("/monitors/{monitor_id}", dependencies=[Depends(require_api_key(SCOPE_WRITE))])
async def update_monitor(monitor_id: str, body: MonitorRequest,
                         service: MonitorService = Depends(get_monitor_service)) -> MonitorResponse:
    return service.build_response(await service.update(monitor_id, body))


@router.delete("/monitors/{monitor_id}", status_code=204, dependencies=[Depends(require_api_key(SCOPE_WRITE))])
async def delete_monitor(monitor_id: str, service: MonitorService = Depends(get_monitor_service)) -> Response:
    await service.delete(monitor_id)
    return Response(status_code=204)


@router.get("/monitors/{monitor_id}/checks", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def list_checks(monitor_id: str, limit: int = Query(100, ge=1, le=1000),
                      service: MonitorService = Depends(get_monitor_service)) -> CheckListResponse:
    """Most recent checks first (kept for 30 days)."""
    return service.build_checks_response(await service.checks(monitor_id, limit))


@router.post("/runs", dependencies=[Depends(require_api_key(SCOPE_RUN))])
async def run_checks(service: MonitorService = Depends(get_monitor_service)) -> RunResponse:
    """Checks every monitor that is due, now. The Worker's cron does this every minute."""
    return service.build_run_response(await service.run())


@router.get("/status")
async def status_page(service: MonitorService = Depends(get_monitor_service)) -> StatusResponse:
    """Public: the monitors marked `public`, their status and 24-hour uptime. No URLs or errors."""
    return await service.build_status_response()
