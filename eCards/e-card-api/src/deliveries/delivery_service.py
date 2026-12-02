from typing import Optional

from wiltech_labs_rest import (
    API_PREFIX,
    Link,
    Message,
    MessageType,
    choice_field,
    read_only,
)

from cards.card_repository import CardRepository
from deliveries.constants import (
    DELIVERIES_DATA_NAME,
    DELIVERY_DATA_NAME,
    LINK_CANCEL_DELIVERY,
    LINK_ORDER,
    LINK_REVOKE_DELIVERY,
    LINK_SELF,
    LINK_VIEW_CARD,
)
from deliveries.delivery_repository import DeliveryRepository
from deliveries.enums import DeliveryStatus
from deliveries.models import DeliveryModel
from deliveries.schemas import (
    DeliveryDTO,
    DeliveryListResponse,
    DeliveryMetadata,
    DeliveryResponse,
    ReplyDTO,
)
from orders.order_repository import OrderRepository


class DeliveryService:
    """The sender's view of their sent cards: status, opens and thank-you replies."""

    def __init__(self, deliveries: DeliveryRepository, orders: OrderRepository, cards: CardRepository) -> None:
        self.deliveries = deliveries
        self.orders = orders
        self.cards = cards

    async def get_deliveries(self, owner_key: str) -> list[DeliveryDTO]:
        return await self._to_dtos(await self.deliveries.get_by_owner(owner_key))

    async def cancel(self, owner_key: str, delivery_id: str) -> Optional[DeliveryDTO]:
        delivery = await self._get_owned(owner_key, delivery_id)
        if delivery is None:
            return None
        await self.deliveries.cancel(delivery_id)
        refreshed = await self.deliveries.get_by_id(delivery_id)
        return (await self._to_dtos([refreshed]))[0] if refreshed else None

    async def revoke(self, owner_key: str, delivery_id: str) -> Optional[DeliveryDTO]:
        """Switch off the recipient's link of a card already sent."""
        delivery = await self._get_owned(owner_key, delivery_id)
        if delivery is None:
            return None
        await self.deliveries.revoke(delivery_id)
        refreshed = await self.deliveries.get_by_id(delivery_id)
        return (await self._to_dtos([refreshed]))[0] if refreshed else None

    async def _get_owned(self, owner_key: str, delivery_id: str) -> Optional[DeliveryModel]:
        delivery = await self.deliveries.get_by_id(delivery_id)
        if delivery is None:
            return None
        order = await self.orders.get_by_id(delivery.order_id)
        return delivery if order and order.owner_key == owner_key else None

    async def _to_dtos(self, deliveries: list[DeliveryModel]) -> list[DeliveryDTO]:
        replies = await self.deliveries.get_replies([delivery.id for delivery in deliveries])
        titles: dict[str, str] = {}
        for delivery in deliveries:
            if delivery.card_id not in titles:
                card = await self.cards.get_by_id(delivery.card_id)
                titles[delivery.card_id] = card.title if card else ""
        return [
            DeliveryDTO(
                id=delivery.id,
                order_id=delivery.order_id,
                card_id=delivery.card_id,
                card_title=titles[delivery.card_id],
                recipient_name=delivery.recipient_name,
                recipient_email=delivery.recipient_email,
                personal_message=delivery.personal_message,
                status=delivery.status,
                scheduled_at=delivery.scheduled_at,
                sent_at=delivery.sent_at,
                opened_at=delivery.opened_at,
                view_path=f"/c/{delivery.view_token}",
                replies=[
                    ReplyDTO(id=reply.id, message=reply.message, created_date=reply.created_date)
                    for reply in replies.get(delivery.id, [])
                ],
                links=self.build_links(delivery),
            )
            for delivery in deliveries
        ]

    @staticmethod
    def build_links(delivery: DeliveryModel) -> dict[str, Link]:
        links = {
            LINK_SELF: Link(href=f"{API_PREFIX}/deliveries/{delivery.id}", method="GET"),
            LINK_ORDER: Link(href=f"{API_PREFIX}/orders/{delivery.order_id}", method="GET"),
        }
        if delivery.status in (DeliveryStatus.SCHEDULED, DeliveryStatus.SENT):
            links[LINK_VIEW_CARD] = Link(href=f"{API_PREFIX}/c/{delivery.view_token}?preview=true", method="GET")
        if delivery.status is DeliveryStatus.SENT:
            links[LINK_REVOKE_DELIVERY] = Link(href=f"{API_PREFIX}/deliveries/{delivery.id}/revoke", method="POST")
        if delivery.status is DeliveryStatus.SCHEDULED:
            links[LINK_CANCEL_DELIVERY] = Link(href=f"{API_PREFIX}/deliveries/{delivery.id}/cancel", method="POST")
        return links

    @staticmethod
    def build_metadata() -> DeliveryMetadata:
        return DeliveryMetadata(
            id=read_only(hidden=True),
            status=choice_field(DeliveryStatus).model_copy(update={"readOnly": True}),
        )

    def build_response(self, delivery: DeliveryDTO) -> DeliveryResponse:
        messages = []
        if delivery.status is DeliveryStatus.REVOKED:
            messages.append(Message(type=MessageType.INFO, value="The link is switched off; the card can't be opened any more."))
        if delivery.status is DeliveryStatus.CANCELLED:
            messages.append(Message(
                type=MessageType.INFO,
                value="Delivery cancelled. Contact us if you'd like a refund for this card.",
            ))
        return DeliveryResponse.of(DELIVERY_DATA_NAME, delivery, self.build_metadata(), messages=messages)

    def build_list_response(self, deliveries: list[DeliveryDTO]) -> DeliveryListResponse:
        return DeliveryListResponse.of(DELIVERIES_DATA_NAME, deliveries, self.build_metadata())
