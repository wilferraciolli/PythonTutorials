from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.responses import JSONResponse
from wiltech_labs_auth import ServiceCaller, require_api_key

from webhooks.factory import build_webhook_service
from webhooks.schemas import EventListResponse, EventResponse, InboxListResponse, InboxRequest, InboxResponse, RunResponse
from webhooks.webhook_service import WebhookService

READ, WRITE, RUN = "webhooks:read", "webhooks:write", "webhooks:run"

api = APIRouter(tags=["webhook inboxes"])
# Public and at the root: what providers call. The token in the path is the secret.
capture = APIRouter(tags=["capture"])


def get_webhook_service(request: Request) -> WebhookService:
    return build_webhook_service(request, str(request.base_url))


@capture.api_route("/hooks/{token}", methods=["POST", "PUT", "PATCH", "GET"])
async def capture_webhook(token: str, request: Request,
                          service: WebhookService = Depends(get_webhook_service)) -> JSONResponse:
    """Stores the request as an event (and relays it). 401 on a bad signature, but the event is still stored."""
    event = await service.capture(token, request.method, request.url.query, request.headers, await request.body())
    return JSONResponse({"received": True, "event_id": event.id})


@api.post("/inboxes", status_code=201)
async def create_inbox(body: InboxRequest, caller: ServiceCaller = Depends(require_api_key(WRITE)),
                       service: WebhookService = Depends(get_webhook_service)) -> InboxResponse:
    return service.inbox_response(await service.create_inbox(body, caller))


@api.get("/inboxes")
async def list_inboxes(caller: ServiceCaller = Depends(require_api_key(READ)),
                       service: WebhookService = Depends(get_webhook_service)) -> InboxListResponse:
    return service.inbox_list_response(await service.list_inboxes(caller))


@api.get("/inboxes/{inbox_id}")
async def get_inbox(inbox_id: str, caller: ServiceCaller = Depends(require_api_key(READ)),
                    service: WebhookService = Depends(get_webhook_service)) -> InboxResponse:
    return service.inbox_response(await service.get_inbox(inbox_id, caller))


@api.put("/inboxes/{inbox_id}")
async def update_inbox(inbox_id: str, body: InboxRequest, caller: ServiceCaller = Depends(require_api_key(WRITE)),
                       service: WebhookService = Depends(get_webhook_service)) -> InboxResponse:
    return service.inbox_response(await service.update_inbox(inbox_id, body, caller))


@api.delete("/inboxes/{inbox_id}", status_code=204)
async def delete_inbox(inbox_id: str, caller: ServiceCaller = Depends(require_api_key(WRITE)),
                       service: WebhookService = Depends(get_webhook_service)) -> Response:
    await service.delete_inbox(inbox_id, caller)
    return Response(status_code=204)


@api.get("/inboxes/{inbox_id}/events")
async def list_events(inbox_id: str, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
                      caller: ServiceCaller = Depends(require_api_key(READ)),
                      service: WebhookService = Depends(get_webhook_service)) -> EventListResponse:
    """Newest first, without bodies (kept 30 days)."""
    return service.event_list_response(await service.list_events(inbox_id, caller, limit, offset))


@api.get("/events/{event_id}")
async def get_event(event_id: str, caller: ServiceCaller = Depends(require_api_key(READ)),
                    service: WebhookService = Depends(get_webhook_service)) -> EventResponse:
    """The full event: headers (credentials redacted) and body."""
    return service.event_response(await service.get_event(event_id, caller))


@api.post("/events/{event_id}/replays")
async def replay_event(event_id: str, caller: ServiceCaller = Depends(require_api_key(WRITE)),
                       service: WebhookService = Depends(get_webhook_service)) -> EventResponse:
    """Relays the event to the inbox's forward_url again, now."""
    return service.event_response(await service.replay(event_id, caller))


@api.post("/runs", dependencies=[Depends(require_api_key(RUN))])
async def run_retries(service: WebhookService = Depends(get_webhook_service)) -> RunResponse:
    """Retries relays that are due. The Worker's cron does this every minute."""
    return service.run_response(await service.run())
