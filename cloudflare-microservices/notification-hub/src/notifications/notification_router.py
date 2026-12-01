from fastapi import APIRouter, Depends, Query, Request
from wiltech_labs_auth import ServiceCaller, require_api_key
from wiltech_labs_core import get_database

from notifications.channels.factory import get_senders
from notifications.notification_repository import NotificationRepository
from notifications.notification_service import NotificationService
from notifications.schemas import (
    ChannelListResponse, NotificationCreateRequest, NotificationListResponse, NotificationResponse,
    NotificationTemplateResponse,
)

SCOPE_SEND = "notifications:send"
SCOPE_READ = "notifications:read"

router = APIRouter(tags=["notifications"])


def get_notification_service(request: Request) -> NotificationService:
    return NotificationService(get_senders(request), NotificationRepository(get_database(request)))


@router.post("/notifications", status_code=201)
async def send_notification(
        body: NotificationCreateRequest,
        caller: ServiceCaller = Depends(require_api_key(SCOPE_SEND)),
        service: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    """Sends to every configured channel (or `channels`) at once. 502 if every channel fails."""
    dto, messages = await service.send(body, caller)
    return service.build_response(dto, messages)


@router.get("/notifications", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def list_notifications(
        limit: int = Query(50, ge=1, le=200),
        offset: int = Query(0, ge=0),
        service: NotificationService = Depends(get_notification_service),
) -> NotificationListResponse:
    """Recent notifications, newest first, with each channel's outcome."""
    return service.build_list_response(await service.list(limit, offset))


@router.get("/notifications/template", dependencies=[Depends(require_api_key(SCOPE_SEND))])
async def get_notification_template(
        service: NotificationService = Depends(get_notification_service)) -> NotificationTemplateResponse:
    return service.build_template_response()


@router.get("/notifications/{notification_id}", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def get_notification(
        notification_id: str, service: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    return service.build_response(await service.get(notification_id))


@router.get("/channels", dependencies=[Depends(require_api_key(SCOPE_READ))])
async def list_channels(service: NotificationService = Depends(get_notification_service)) -> ChannelListResponse:
    """Every channel and whether it is configured here."""
    return service.build_channels_response()
