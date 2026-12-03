import base64
import secrets
from datetime import datetime, timedelta
from typing import Mapping, Optional
from uuid import uuid4

from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import AppError, ConflictError, InvalidInputError, NotFoundError
from wiltech_labs_rest import API_PREFIX, Link, NoMetadata, utc_now

from webhooks.enums import BodyEncoding, ForwardStatus, Verification
from webhooks.forwarder import Forwarder, check_public_url
from webhooks.models import EventModel, InboxModel
from webhooks.schemas import (
    EventDTO, EventListResponse, EventResponse, EventSummaryDTO, InboxDTO, InboxListResponse, InboxRequest,
    InboxResponse, RunDTO, RunResponse,
)
from webhooks.signatures import verify
from webhooks.webhook_repository import WebhookRepository

MAX_BODY_BYTES = 1024 * 1024
# After a failed relay, wait this long before the next attempt (5 attempts in all, over about 2.5 hours).
RETRY_DELAYS = (timedelta(minutes=1), timedelta(minutes=5), timedelta(minutes=30), timedelta(minutes=120))
MAX_RETRIES_PER_RUN = 40
EVENT_RETENTION = timedelta(days=30)
REDACTED_HEADERS = {"authorization", "proxy-authorization", "cookie", "x-api-key"}


class PayloadTooLargeError(AppError):
    status_code = 413


class InvalidSignatureError(AppError):
    """The event was stored, but its signature didn't verify: the provider sees 401."""
    status_code = 401


class WebhookService:
    def __init__(self, repository: WebhookRepository, forwarder: Forwarder, base_url: str) -> None:
        self.repository = repository
        self.forwarder = forwarder
        self.base_url = base_url.rstrip("/")

    # --- Inboxes -------------------------------------------------------------

    async def create_inbox(self, request: InboxRequest, caller: ServiceCaller) -> InboxDTO:
        self._check(request, request.signing_secret)
        inbox = InboxModel(id=str(uuid4()), name=request.name, token=secrets.token_urlsafe(24),
                           verification=request.verification, signing_secret=request.signing_secret,
                           signature_header=request.signature_header, forward_url=request.forward_url,
                           owner_key_id=caller.key_id, created_date=utc_now())
        return await self.to_inbox_dto(await self.repository.save_inbox(inbox))

    async def update_inbox(self, inbox_id: str, request: InboxRequest, caller: ServiceCaller) -> InboxDTO:
        inbox = await self._owned(inbox_id, caller)
        secret = request.signing_secret or inbox.signing_secret  # left out on PUT = keep it
        self._check(request, secret)
        updated = inbox.model_copy(update={
            "name": request.name, "verification": request.verification, "signing_secret": secret,
            "signature_header": request.signature_header, "forward_url": request.forward_url})
        return await self.to_inbox_dto(await self.repository.save_inbox(updated))

    async def list_inboxes(self, caller: ServiceCaller) -> list[InboxDTO]:
        return [await self.to_inbox_dto(inbox) for inbox in await self.repository.list_inboxes(caller.key_id)]

    async def get_inbox(self, inbox_id: str, caller: ServiceCaller) -> InboxDTO:
        return await self.to_inbox_dto(await self._owned(inbox_id, caller))

    async def delete_inbox(self, inbox_id: str, caller: ServiceCaller) -> None:
        await self._owned(inbox_id, caller)
        await self.repository.delete_inbox(inbox_id)

    @staticmethod
    def _check(request: InboxRequest, secret: Optional[str]) -> None:
        if request.verification != Verification.NONE and not secret:
            raise InvalidInputError(f"{request.verification.value} verification needs a signing_secret.")
        if request.forward_url:
            check_public_url(request.forward_url)

    # --- Capturing (public) --------------------------------------------------

    async def capture(self, token: str, method: str, query: str, headers: Mapping[str, str], body: bytes) -> EventModel:
        inbox = await self.repository.get_inbox_by_token(token)
        if inbox is None:
            raise NotFoundError("Unknown webhook URL.")
        if len(body) > MAX_BODY_BYTES:
            raise PayloadTooLargeError("The payload is larger than 1 MB.")

        lowered = {name.lower(): value for name, value in headers.items()}
        valid = verify(inbox.verification, inbox.signing_secret, inbox.signature_header, lowered, body)
        try:
            text, encoding = body.decode("utf-8"), BodyEncoding.UTF8
        except UnicodeDecodeError:
            text, encoding = base64.b64encode(body).decode(), BodyEncoding.BASE64

        status = (ForwardStatus.NONE if not inbox.forward_url
                  else ForwardStatus.REJECTED if valid is False else ForwardStatus.PENDING)
        event = EventModel(
            id=str(uuid4()), inbox_id=inbox.id, received_date=utc_now(), method=method, query=query or None,
            headers={name: ("[redacted]" if name in REDACTED_HEADERS else value) for name, value in lowered.items()},
            content_type=lowered.get("content-type"), body=text, body_encoding=encoding, size_bytes=len(body),
            signature_valid=valid, forward_status=status,
        )
        event = await self.repository.save_event(event)  # stored first: nothing is lost if the relay fails

        if status == ForwardStatus.PENDING:
            event = await self._forward(inbox, event, utc_now())
        if valid is False:
            raise InvalidSignatureError(f"Invalid signature; stored as event {event.id} for inspection.")
        return event

    # --- Events --------------------------------------------------------------

    async def list_events(self, inbox_id: str, caller: ServiceCaller, limit: int, offset: int) -> list[EventSummaryDTO]:
        await self._owned(inbox_id, caller)
        return [self.to_summary(e) for e in await self.repository.list_events(inbox_id, limit, offset)]

    async def get_event(self, event_id: str, caller: ServiceCaller) -> EventDTO:
        event, _ = await self._owned_event(event_id, caller)
        return self.to_event_dto(event)

    async def replay(self, event_id: str, caller: ServiceCaller) -> EventDTO:
        """Relay again now, whatever happened before (resets the retry schedule)."""
        event, inbox = await self._owned_event(event_id, caller)
        if not inbox.forward_url:
            raise ConflictError("This inbox has no forward_url to replay to.")
        if event.signature_valid is False:
            raise ConflictError("This event failed signature verification, so it is never relayed.")
        event = event.model_copy(update={"forward_attempts": 0})
        return self.to_event_dto(await self._forward(inbox, event, utc_now()))

    # --- Retries (cron or POST /runs) ----------------------------------------

    async def run(self, now: Optional[datetime] = None) -> RunDTO:
        now = now or utc_now()
        counts = {"retried": 0, "delivered": 0, "failed": 0, "gave_up": 0}
        inboxes: dict[str, Optional[InboxModel]] = {}
        for event in await self.repository.due_for_retry(now, MAX_RETRIES_PER_RUN):
            if event.inbox_id not in inboxes:
                inboxes[event.inbox_id] = await self.repository.get_inbox(event.inbox_id)
            inbox = inboxes[event.inbox_id]
            if inbox is None or not inbox.forward_url:
                await self.repository.save_event(event.model_copy(update={"forward_status": ForwardStatus.GAVE_UP,
                                                                          "next_attempt_date": None}))
                counts["gave_up"] += 1
                continue
            result = await self._forward(inbox, event, now)
            counts["retried"] += 1
            key = {ForwardStatus.DELIVERED: "delivered", ForwardStatus.GAVE_UP: "gave_up"}.get(result.forward_status,
                                                                                               "failed")
            counts[key] += 1
        await self.repository.delete_events_before(now - EVENT_RETENTION)
        return RunDTO(**counts)

    async def _forward(self, inbox: InboxModel, event: EventModel, now: datetime) -> EventModel:
        body = base64.b64decode(event.body) if event.body_encoding == BodyEncoding.BASE64 else event.body.encode()
        result = await self.forwarder.forward(inbox.forward_url, event, body)
        attempts = event.forward_attempts + 1
        if result.ok:
            status, next_at = ForwardStatus.DELIVERED, None
        elif attempts > len(RETRY_DELAYS):
            status, next_at = ForwardStatus.GAVE_UP, None
        else:
            status, next_at = ForwardStatus.FAILED, now + RETRY_DELAYS[attempts - 1]
        return await self.repository.save_event(event.model_copy(update={
            "forward_status": status, "forward_attempts": attempts, "next_attempt_date": next_at,
            "last_forward_status": result.status, "last_forward_error": result.error}))

    # --- Rules and shaping ---------------------------------------------------

    async def _owned(self, inbox_id: str, caller: ServiceCaller) -> InboxModel:
        inbox = await self.repository.get_inbox(inbox_id)
        if inbox is None or inbox.owner_key_id != caller.key_id:
            raise NotFoundError("Inbox not found.")
        return inbox

    async def _owned_event(self, event_id: str, caller: ServiceCaller) -> tuple[EventModel, InboxModel]:
        event = await self.repository.get_event(event_id)
        inbox = await self.repository.get_inbox(event.inbox_id) if event else None
        if event is None or inbox is None or inbox.owner_key_id != caller.key_id:
            raise NotFoundError("Event not found.")
        return event, inbox

    async def to_inbox_dto(self, inbox: InboxModel) -> InboxDTO:
        url = f"{API_PREFIX}/inboxes/{inbox.id}"
        return InboxDTO(
            id=inbox.id, name=inbox.name, capture_url=f"{self.base_url}/hooks/{inbox.token}",
            verification=inbox.verification, has_signing_secret=bool(inbox.signing_secret),
            signature_header=inbox.signature_header, forward_url=inbox.forward_url,
            events=await self.repository.count_events(inbox.id), created_date=inbox.created_date,
            links={"self": Link(href=url, method="GET"), "updateInbox": Link(href=url, method="PUT"),
                   "deleteInbox": Link(href=url, method="DELETE"), "events": Link(href=f"{url}/events", method="GET")})

    @staticmethod
    def _event_links(event: EventModel) -> dict[str, Link]:
        url = f"{API_PREFIX}/events/{event.id}"
        return {"self": Link(href=url, method="GET"), "replay": Link(href=f"{url}/replays", method="POST")}

    def to_summary(self, event: EventModel) -> EventSummaryDTO:
        return EventSummaryDTO(**event.model_dump(exclude={"query", "headers", "body", "body_encoding"}),
                               links=self._event_links(event))

    def to_event_dto(self, event: EventModel) -> EventDTO:
        return EventDTO(**event.model_dump(), links=self._event_links(event))

    @staticmethod
    def inbox_response(dto: InboxDTO) -> InboxResponse:
        return InboxResponse.of("inbox", dto, NoMetadata())

    @staticmethod
    def inbox_list_response(dtos: list[InboxDTO]) -> InboxListResponse:
        return InboxListResponse.of("inboxes", dtos, NoMetadata(),
                                    meta_links={"createInbox": Link(href=f"{API_PREFIX}/inboxes", method="POST")})

    @staticmethod
    def event_response(dto: EventDTO) -> EventResponse:
        return EventResponse.of("event", dto, NoMetadata())

    @staticmethod
    def event_list_response(dtos: list[EventSummaryDTO]) -> EventListResponse:
        return EventListResponse.of("events", dtos, NoMetadata())

    @staticmethod
    def run_response(dto: RunDTO) -> RunResponse:
        return RunResponse.of("run", dto, NoMetadata())
