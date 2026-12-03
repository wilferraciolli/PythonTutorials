from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse

from monitors.monitor_router import get_monitor_service
from monitors.monitor_service import MonitorService

# Public and at the root, so a job can call it with nothing but curl:
#   backup.sh && curl -fsS https://uptime.example.com/ping/<token>
# The token itself is the secret.
router = APIRouter(tags=["heartbeats"])


@router.api_route("/ping/{token}", methods=["GET", "POST", "HEAD"], response_class=PlainTextResponse)
async def ping(token: str, service: MonitorService = Depends(get_monitor_service)) -> PlainTextResponse:
    await service.ping(token)
    return PlainTextResponse("OK\n", headers={"Cache-Control": "no-store"})
