import asyncio
import logging
from datetime import timedelta
from typing import Optional
from uuid import uuid4

from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import AppError, InvalidInputError, NotConfiguredError, NotFoundError, UpstreamError
from wiltech_labs_rest import (
    API_PREFIX, EmbeddedRef, FieldMetadata, Link, Message, MessageType, NoMetadata, choice_field, utc_now,
)

from notifications.channels.base import Note, Sender
from notifications.enums import Channel, DeliveryStatus, NotificationStatus
from notifications.models import DeliveryModel, NotificationModel
from notifications.notification_repository import NotificationRepository
from notifications.schemas import (
    ChannelDTO, ChannelListResponse, DeliveryDTO, NotificationCreateRequest, NotificationDTO,
    NotificationListResponse, NotificationResponse, NotificationTemplateMetadata, NotificationTemplateResponse,
)

logger = logging.getLogger(__name__)

NOTIFICATIONS_URL = f"{API_PREFIX}/notifications"


class AllChannelsFailedError(UpstreamError):  # 502
    """Every channel refused. The notification is still saved, so its id is in the message."""


class NotificationService:
    def __init__(self, senders: dict[Channel, Sender], repository: NotificationRepository) -> None:
        self.senders = senders
        self.repository = repository

    async def send(self, request: NotificationCreateRequest,
                   caller: ServiceCaller) -> tuple[NotificationDTO, list[Message]]:
        targets = self._targets(request.channels)
        now = utc_now()

        if request.dedupe_key:
            previous = await self.repository.find_delivered_since(
                request.dedupe_key, now - timedelta(minutes=request.dedupe_minutes))
            if previous is not None:
                model = await self.repository.create(self._model(request, caller, NotificationStatus.SUPPRESSED, [], now))
                return self.to_dto(model), [Message(type=MessageType.INFO, value=(
                    f"Not sent: notification {previous.id} with the same dedupe_key went out "
                    f"within the last {request.dedupe_minutes} minutes."))]

        notification_id = str(uuid4())
        note = Note(id=notification_id, title=request.title, message=request.message, priority=request.priority,
                    url=request.url, tags=request.tags)
        # Every channel at once: total time is the slowest channel, not the sum.
        results = await asyncio.gather(*(self._deliver(self.senders[channel], note) for channel in targets))
        deliveries = list(results)

        sent = sum(d.status == DeliveryStatus.SENT for d in deliveries)
        status = (NotificationStatus.SENT if sent == len(deliveries)
                  else NotificationStatus.FAILED if sent == 0 else NotificationStatus.PARTIAL)
        model = await self.repository.create(
            self._model(request, caller, status, deliveries, now, notification_id))

        if status == NotificationStatus.FAILED:
            raise AllChannelsFailedError(f"Every channel failed; see notification {model.id} for the reasons.")
        messages = []
        if status == NotificationStatus.PARTIAL:
            failed = ", ".join(d.channel.value for d in deliveries if d.status == DeliveryStatus.FAILED)
            messages.append(Message(type=MessageType.WARNING, value=f"Not delivered to {failed}; see `deliveries`."))
        return self.to_dto(model), messages

    async def get(self, notification_id: str) -> NotificationDTO:
        model = await self.repository.get_by_id(notification_id)
        if model is None:
            raise NotFoundError("Notification not found.")
        return self.to_dto(model)

    async def list(self, limit: int, offset: int) -> list[NotificationDTO]:
        return [self.to_dto(model) for model in await self.repository.list_recent(limit, offset)]

    def _targets(self, requested: Optional[list[Channel]]) -> list[Channel]:
        if not self.senders:
            raise NotConfiguredError("No channel is configured (see .env.example)")
        if not requested:
            return list(self.senders)
        missing = [channel.value for channel in requested if channel not in self.senders]
        if missing:
            raise InvalidInputError(f"Not configured here: {', '.join(missing)}. GET /api/channels lists what is.")
        return list(dict.fromkeys(requested))

    @staticmethod
    async def _deliver(sender: Sender, note: Note) -> DeliveryModel:
        try:
            await sender.send(note)
            return DeliveryModel(channel=sender.channel, status=DeliveryStatus.SENT)
        except AppError as exc:  # UpstreamError, TooManyRequestsError
            logger.warning("Channel %s failed: %s", sender.channel.value, exc.detail)
            return DeliveryModel(channel=sender.channel, status=DeliveryStatus.FAILED, error=exc.detail)

    @staticmethod
    def _model(request, caller, status, deliveries, created_date, notification_id=None) -> NotificationModel:
        return NotificationModel(
            id=notification_id or str(uuid4()), title=request.title, message=request.message,
            priority=request.priority, url=request.url, tags=request.tags, dedupe_key=request.dedupe_key,
            status=status, deliveries=deliveries, sender_key_id=caller.key_id, created_date=created_date,
        )

    # --- Shaping -------------------------------------------------------------

    @staticmethod
    def to_dto(model: NotificationModel) -> NotificationDTO:
        return NotificationDTO(
            id=model.id, title=model.title, message=model.message, priority=model.priority, url=model.url,
            tags=model.tags, dedupe_key=model.dedupe_key, status=model.status,
            deliveries=[DeliveryDTO(**d.model_dump()) for d in model.deliveries],
            created_date=model.created_date,
            links={"self": Link(href=f"{NOTIFICATIONS_URL}/{model.id}", method="GET")},
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {"sendNotification": Link(href=NOTIFICATIONS_URL, method="POST"),
                "notificationTemplate": Link(href=f"{NOTIFICATIONS_URL}/template", method="GET"),
                "channels": Link(href=f"{API_PREFIX}/channels", method="GET")}

    def build_response(self, dto: NotificationDTO, messages: Optional[list[Message]] = None) -> NotificationResponse:
        return NotificationResponse.of("notification", dto, NoMetadata(), messages=messages)

    def build_list_response(self, dtos: list[NotificationDTO]) -> NotificationListResponse:
        return NotificationListResponse.of("notifications", dtos, NoMetadata(), meta_links=self.build_meta_links())

    def build_template_response(self) -> NotificationTemplateResponse:
        template = NotificationCreateRequest.model_construct(
            title="", message="", priority=NotificationCreateRequest.model_fields["priority"].default,
            url=None, tags=[], channels=None, dedupe_key=None, dedupe_minutes=60)
        metadata = NotificationTemplateMetadata(
            title=FieldMetadata(mandatory=True, maxLength=200),
            message=FieldMetadata(mandatory=True, maxLength=4000),
            priority=choice_field(type(template.priority)),
            # Only the channels configured here can be chosen.
            channels=FieldMetadata(values=[EmbeddedRef(id=c.value, value=c.value.title()) for c in self.senders]),
        )
        return NotificationTemplateResponse.of("notification", template, metadata, meta_links=self.build_meta_links())

    def build_channels_response(self) -> ChannelListResponse:
        channels = [ChannelDTO(channel=channel, configured=channel in self.senders) for channel in Channel]
        return ChannelListResponse.of("channels", channels, NoMetadata())
