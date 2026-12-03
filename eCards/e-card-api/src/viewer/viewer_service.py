import logging
from uuid import uuid4

from wiltech_labs_core import (
    EmailSender,
    InvalidInputError,
    NotFoundError,
    TooManyRequestsError,
)
from wiltech_labs_rest import (
    API_PREFIX,
    FieldMetadata,
    Link,
    Message,
    MessageType,
    NoMetadata,
    to_db_datetime,
    utc_now,
)

from cards.card_repository import CardRepository
from cards.card_service import CardService
from core.language import DEFAULT_LANGUAGE
from deliveries.block_repository import ALL_SENDERS, BlockRepository
from deliveries.delivery_repository import DeliveryRepository
from deliveries.emails import reply_email
from deliveries.enums import DeliveryStatus
from deliveries.models import DeliveryModel, ReplyModel
from deliveries.schemas import ReplyDTO
from orders.order_repository import OrderRepository
from viewer.constants import (
    BLOCK_DATA_NAME,
    LINK_BLOCK,
    LINK_REPLY,
    MAX_REPLIES_PER_CARD,
    MAX_REPLY_LENGTH,
    RECEIVED_CARD_DATA_NAME,
    REPLY_DATA_NAME,
)
from viewer.schemas import (
    BlockDTO,
    BlockResponse,
    BlockScope,
    ReceivedCardDTO,
    ReceivedCardMetadata,
    ReceivedCardResponse,
    ReplyResponse,
)

logger = logging.getLogger(__name__)

# A recipient's link works once the card is paid for; a cancelled or
# refunded delivery's link stops working.
VIEWABLE = (DeliveryStatus.SCHEDULED, DeliveryStatus.SENDING, DeliveryStatus.SENT)


class ViewerService:
    """The recipient's side: open a card from its secret link, and say thank you."""

    def __init__(
        self,
        deliveries: DeliveryRepository,
        orders: OrderRepository,
        cards: CardRepository,
        card_service: CardService,
        email_sender: EmailSender,
        ui_base: str,
        blocks: BlockRepository,
    ) -> None:
        self.blocks = blocks
        self.deliveries = deliveries
        self.orders = orders
        self.cards = cards
        self.card_service = card_service
        self.email_sender = email_sender
        self.ui_base = ui_base

    async def open_card(self, token: str, preview: bool) -> ReceivedCardDTO:
        delivery = await self._get_viewable(token)
        if not preview and delivery.status is DeliveryStatus.SENT and delivery.opened_at is None:
            await self.deliveries.mark_opened(delivery.id, to_db_datetime(utc_now()))
        return await self._to_dto(delivery, token)

    async def reply(self, token: str, message: str) -> ReplyDTO:
        delivery = await self._get_viewable(token)
        message = message.strip()
        if not message:
            raise InvalidInputError("Write a message first.")
        if await self.deliveries.count_replies(delivery.id) >= MAX_REPLIES_PER_CARD:
            raise TooManyRequestsError("You've already sent the most replies this card allows.")

        reply = await self.deliveries.add_reply(ReplyModel(
            id=str(uuid4()), delivery_id=delivery.id, message=message, created_date=utc_now(),
        ))

        order = await self.orders.get_by_id(delivery.order_id)
        card = await self.cards.get_by_id(delivery.card_id)
        if order:
            try:
                await self.email_sender.send(reply_email(
                    reply_id=reply.id,
                    sender_email=order.sender_email,
                    recipient_name=delivery.recipient_name,
                    card_title=card.title if card else "your card",
                    message=message,
                    dashboard_url=f"{self.ui_base}/my-cards",
                    language=card.language if card else DEFAULT_LANGUAGE,
                ))
            except Exception as error:  # noqa: BLE001 - the reply is saved and shows on the dashboard
                logger.warning("reply notification %s was not sent: %r", reply.id, error)

        return ReplyDTO(id=reply.id, message=reply.message, created_date=reply.created_date)

    async def block(self, token: str, scope: BlockScope) -> BlockDTO:
        """
        The recipient asks not to get cards: from this sender, or from eCards
        at all. Works even after the card's link was switched off, so the
        email's unsubscribe link always works. Cards not sent yet are stopped.
        """
        delivery = await self.deliveries.get_by_token(token) if token else None
        order = await self.orders.get_by_id(delivery.order_id) if delivery else None
        if delivery is None or order is None or delivery.status is DeliveryStatus.PENDING_PAYMENT:
            raise NotFoundError("This card link isn't valid.")

        sender = order.sender_email if scope is BlockScope.SENDER else ALL_SENDERS
        await self.blocks.block(delivery.recipient_email, sender, to_db_datetime(utc_now()))
        await self.deliveries.block_scheduled(
            delivery.recipient_email, order.sender_email if scope is BlockScope.SENDER else None
        )
        return BlockDTO(scope=scope, sender_name=order.sender_name)

    async def _get_viewable(self, token: str) -> DeliveryModel:
        delivery = await self.deliveries.get_by_token(token) if token else None
        if delivery is None or delivery.status not in VIEWABLE:
            raise NotFoundError("This card link isn't valid any more.")
        return delivery

    async def _to_dto(self, delivery: DeliveryModel, token: str) -> ReceivedCardDTO:
        order = await self.orders.get_by_id(delivery.order_id)
        card = await self.cards.get_by_id(delivery.card_id)
        if order is None or card is None:
            raise NotFoundError("This card link isn't valid any more.")
        replies_left = max(0, MAX_REPLIES_PER_CARD - await self.deliveries.count_replies(delivery.id))
        links = {LINK_BLOCK: Link(href=f"{API_PREFIX}/c/{token}/block", method="POST")}
        if replies_left:
            links[LINK_REPLY] = Link(href=f"{API_PREFIX}/c/{token}/replies", method="POST")
        return ReceivedCardDTO(
            recipient_name=delivery.recipient_name,
            sender_name=order.sender_name,
            personal_message=delivery.personal_message,
            sent_at=delivery.sent_at,
            replies_left=replies_left,
            card=await self.card_service.to_dto(card, with_owner_links=False),
            links=links,
        )

    @staticmethod
    def build_response(received: ReceivedCardDTO) -> ReceivedCardResponse:
        return ReceivedCardResponse.of(
            RECEIVED_CARD_DATA_NAME,
            received,
            ReceivedCardMetadata(reply_message=FieldMetadata(maxLength=MAX_REPLY_LENGTH)),
        )

    @staticmethod
    def build_block_response(block: BlockDTO) -> BlockResponse:
        who = f"from {block.sender_name}" if block.scope is BlockScope.SENDER else "from eCards"
        return BlockResponse.of(
            BLOCK_DATA_NAME,
            block,
            NoMetadata(),
            messages=[Message(type=MessageType.SUCCESS, value=f"Done. You won't get any more cards {who}.")],
        )

    @staticmethod
    def build_reply_response(reply: ReplyDTO) -> ReplyResponse:
        return ReplyResponse.of(
            REPLY_DATA_NAME,
            reply,
            NoMetadata(),
            messages=[Message(type=MessageType.SUCCESS, value="Thank you! Your reply has been sent.")],
        )
