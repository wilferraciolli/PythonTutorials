import logging
from datetime import timedelta
from typing import Optional
from uuid import uuid4

from wiltech_labs_core import (
    ConflictError,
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
    choice_field,
    read_only,
    to_db_datetime,
    utc_now,
)

from card_templates.card_template_repository import CardTemplateRepository
from cards.card_repository import CardRepository
from cards.enums import CardStatus
from core.limits import MAX_ORDERS_PER_DAY, MAX_RECIPIENTS_PER_DAY, day_ago
from core.money import Currency, from_minor
from core.tokens import new_token
from deliveries.block_repository import BlockRepository
from deliveries.delivery_repository import DeliveryRepository
from deliveries.dispatcher import DeliveryDispatcher
from deliveries.emails import receipt_email
from deliveries.enums import DeliveryStatus
from deliveries.models import DeliveryModel
from orders.constants import (
    LINK_CARD,
    LINK_CONFIRM_PAYMENT,
    LINK_PAY,
    LINK_REFUND,
    LINK_SELF,
    MAX_RECIPIENTS,
    MAX_SCHEDULE_DAYS_AHEAD,
    ORDER_DATA_NAME,
    ORDERS_DATA_NAME,
)
from orders.enums import OrderStatus
from orders.models import OrderModel
from orders.order_repository import OrderRepository
from orders.payments import CheckoutRequest, PaymentGateway
from orders.schemas import (
    OrderCreateRequest,
    OrderDTO,
    OrderListResponse,
    OrderMetadata,
    OrderRecipientDTO,
    OrderResponse,
)

logger = logging.getLogger(__name__)


class OrderService:
    """
    Buying a card: price it, take payment, then schedule one delivery per
    recipient. Paying locks the card (ORDERED) so every recipient sees
    exactly what was bought.
    """

    def __init__(
        self,
        orders: OrderRepository,
        deliveries: DeliveryRepository,
        cards: CardRepository,
        templates: CardTemplateRepository,
        gateway: PaymentGateway,
        email_sender: EmailSender,
        dispatcher: DeliveryDispatcher,
        ui_base: str,
        blocks: BlockRepository,
    ) -> None:
        self.blocks = blocks
        self.orders = orders
        self.deliveries = deliveries
        self.cards = cards
        self.templates = templates
        self.gateway = gateway
        self.email_sender = email_sender
        self.dispatcher = dispatcher
        self.ui_base = ui_base

    # --- checkout -----------------------------------------------------------

    async def checkout(self, owner_key: str, card_id: str, request: OrderCreateRequest) -> OrderDTO:
        card = await self.cards.get_by_id(card_id)
        if card is None or card.owner_key != owner_key:
            raise NotFoundError("Card not found")
        if card.status is not CardStatus.DRAFT:
            raise ConflictError("This card has already been bought. Duplicate it to send it to more people.")

        template = await self.templates.get_by_id(card.template_id)
        if template is None or not template.is_published:
            raise InvalidInputError("This card design is no longer available.")

        emails = [recipient.email for recipient in request.recipients]
        if len(set(emails)) != len(emails):
            raise InvalidInputError("Each recipient can only be added once.")
        if len(emails) > MAX_RECIPIENTS:
            raise InvalidInputError(f"A card can be sent to at most {MAX_RECIPIENTS} people per order.")

        orders_today, recipients_today = await self.orders.count_since(owner_key, day_ago())
        if orders_today >= MAX_ORDERS_PER_DAY or recipients_today + len(emails) > MAX_RECIPIENTS_PER_DAY:
            raise TooManyRequestsError(
                f"You can send up to {MAX_RECIPIENTS_PER_DAY} cards a day. Please try again tomorrow."
            )

        blocked = await self.blocks.blocked_recipients(emails, request.sender_email)
        if blocked:
            raise InvalidInputError(
                f"{', '.join(sorted(blocked))} asked not to receive cards from you. Remove them to continue."
            )

        now = utc_now()
        send_at = now if request.send_at is None else request.send_at
        if send_at.tzinfo is None:
            raise InvalidInputError("sendAt needs a time zone offset (send it in UTC, ending in Z).")
        if send_at < now:
            send_at = now
        if send_at > now + timedelta(days=MAX_SCHEDULE_DAYS_AHEAD):
            raise InvalidInputError("Cards can be scheduled at most a year ahead.")

        unit = template.price_minor(request.currency)
        order = OrderModel(
            id=str(uuid4()),
            owner_key=owner_key,
            card_id=card.id,
            currency=request.currency,
            unit_amount_minor=unit,
            quantity=len(request.recipients),
            total_amount_minor=unit * len(request.recipients),
            status=OrderStatus.PENDING,
            sender_name=request.sender_name.strip(),
            sender_email=request.sender_email,
            payment_provider=self.gateway.provider,
            created_date=now,
        )
        deliveries = [
            DeliveryModel(
                id=str(uuid4()),
                order_id=order.id,
                card_id=card.id,
                recipient_name=recipient.name,
                recipient_email=recipient.email,
                personal_message=(recipient.personal_message or "").strip() or None,
                scheduled_at=send_at,
                status=DeliveryStatus.PENDING_PAYMENT,
                view_token=new_token(),
            )
            for recipient in request.recipients
        ]
        await self.orders.db.batch([
            self.orders.insert_statement(order, to_db_datetime(now)),
            *(self.deliveries.insert_statement(delivery) for delivery in deliveries),
        ])

        session = await self.gateway.create_checkout(CheckoutRequest(
            order_id=order.id,
            description=f"eCard “{card.title}” ({template.name}) ×{order.quantity}",
            currency=order.currency,
            unit_amount_minor=unit,
            quantity=order.quantity,
            customer_email=order.sender_email,
            success_url=f"{self.ui_base}/orders/{order.id}?checkout=success",
            cancel_url=f"{self.ui_base}/send/{card.id}?checkout=cancelled",
        ))
        await self.orders.set_checkout(order.id, session.ref, session.url)

        if self.gateway.pays_immediately:
            status = await self.gateway.get_status(session.ref)
            await self.complete_payment(order.id, status.payment_intent)

        return await self._get_dto(order.id)

    async def confirm(self, owner_key: str, order_id: str) -> Optional[OrderDTO]:
        """
        Back from Stripe: ask Stripe whether the order is paid, so the page
        is right even before (or without) the webhook arriving.
        """
        order = await self._get_owned(owner_key, order_id)
        if order is None:
            return None
        if order.status is OrderStatus.PENDING and order.payment_ref:
            status = await self.gateway.get_status(order.payment_ref)
            if status.paid:
                await self.complete_payment(order.id, status.payment_intent)
            elif status.expired:
                await self.expire(order.id)
        return await self._get_dto(order.id)

    async def complete_payment(self, order_id: str, payment_intent: Optional[str]) -> bool:
        """Paid: schedule the deliveries, lock the card, send the receipt and anything due now. Idempotent."""
        if not await self.orders.claim_for_payment(order_id):
            return False

        order = await self.orders.get_by_id(order_id)
        if order is None:
            return False
        await self.orders.db.batch([
            self.orders.record_payment_statement(order_id, to_db_datetime(utc_now()), payment_intent),
            self.deliveries.schedule_paid_statement(order_id),
            ("UPDATE cards SET status = ? WHERE id = ?", (CardStatus.ORDERED.value, order.card_id)),
        ])

        await self._send_receipt(order)
        await self.dispatcher.dispatch_due()
        return True

    async def expire(self, order_id: str) -> None:
        order = await self.orders.get_by_id(order_id)
        if order is None or order.status is not OrderStatus.PENDING:
            return
        await self.orders.db.batch([
            self.orders.set_status_statement(order_id, OrderStatus.CANCELLED),
            self.deliveries.cancel_unsent_statement(order_id),
        ])

    async def refund(self, order_id: str) -> Optional[OrderDTO]:
        """Admin: give the money back and stop any card not sent yet."""
        order = await self.orders.get_by_id(order_id)
        if order is None:
            return None
        if order.status is not OrderStatus.PAID:
            raise ConflictError("Only a paid order can be refunded.")
        if order.payment_intent:
            await self.gateway.refund(order.payment_intent)
        await self.orders.db.batch([
            self.orders.set_status_statement(order_id, OrderStatus.REFUNDED),
            self.deliveries.cancel_unsent_statement(order_id),
        ])
        return await self._get_dto(order_id, admin=True)

    async def _send_receipt(self, order: OrderModel) -> None:
        deliveries = await self.deliveries.get_by_order(order.id)
        card = await self.cards.get_by_id(order.card_id)
        first = min((delivery.scheduled_at for delivery in deliveries), default=utc_now())
        scheduled_text = (
            "is on its way now"
            if first <= utc_now() + timedelta(minutes=1)
            else f"will be delivered on {first.strftime('%d %B %Y at %H:%M')} UTC"
        )
        try:
            await self.email_sender.send(receipt_email(
                order_id=order.id,
                sender_name=order.sender_name,
                sender_email=order.sender_email,
                card_title=card.title if card else "your card",
                quantity=order.quantity,
                total_minor=order.total_amount_minor,
                currency=order.currency,
                recipients=[(delivery.recipient_name, delivery.recipient_email) for delivery in deliveries],
                scheduled_text=scheduled_text,
                order_url=f"{self.ui_base}/orders/{order.id}",
            ))
        except Exception as error:  # noqa: BLE001 - a lost receipt must not undo a payment
            logger.warning("receipt for order %s was not sent: %r", order.id, error)

    # --- queries ------------------------------------------------------------

    async def get_orders(self, owner_key: str) -> list[OrderDTO]:
        return await self._to_dtos(await self.orders.get_by_owner(owner_key))

    async def get_order(self, owner_key: str, order_id: str) -> Optional[OrderDTO]:
        order = await self._get_owned(owner_key, order_id)
        return (await self._to_dtos([order]))[0] if order else None

    async def get_recent_for_admin(self) -> list[OrderDTO]:
        return await self._to_dtos(await self.orders.get_recent(), admin=True)

    async def _get_owned(self, owner_key: str, order_id: str) -> Optional[OrderModel]:
        order = await self.orders.get_by_id(order_id)
        return order if order and order.owner_key == owner_key else None

    async def _get_dto(self, order_id: str, admin: bool = False) -> OrderDTO:
        order = await self.orders.get_by_id(order_id)
        if order is None:
            raise NotFoundError("Order not found")
        return (await self._to_dtos([order], admin))[0]

    async def _to_dtos(self, orders: list[OrderModel], admin: bool = False) -> list[OrderDTO]:
        deliveries = await self.deliveries.get_by_orders([order.id for order in orders])
        titles: dict[str, str] = {}
        for order in orders:
            if order.card_id not in titles:
                card = await self.cards.get_by_id(order.card_id)
                titles[order.card_id] = card.title if card else ""
        return [
            OrderDTO(
                id=order.id,
                card_id=order.card_id,
                card_title=titles[order.card_id],
                currency=order.currency,
                unit_amount=from_minor(order.unit_amount_minor),
                quantity=order.quantity,
                total_amount=from_minor(order.total_amount_minor),
                status=order.status,
                sender_name=order.sender_name,
                sender_email=order.sender_email,
                payment_provider=order.payment_provider,
                checkout_url=order.checkout_url if order.status is OrderStatus.PENDING else None,
                created_date=order.created_date,
                paid_date=order.paid_date,
                recipients=[
                    OrderRecipientDTO(
                        id=delivery.id,
                        name=delivery.recipient_name,
                        email=delivery.recipient_email,
                        status=delivery.status,
                        scheduled_at=delivery.scheduled_at,
                        sent_at=delivery.sent_at,
                        opened_at=delivery.opened_at,
                    )
                    for delivery in deliveries.get(order.id, [])
                ],
                links=self.build_links(order, admin),
            )
            for order in orders
        ]

    @staticmethod
    def build_links(order: OrderModel, admin: bool = False) -> dict[str, Link]:
        url = f"{API_PREFIX}/orders/{order.id}"
        links = {
            LINK_SELF: Link(href=url, method="GET"),
            LINK_CARD: Link(href=f"{API_PREFIX}/cards/{order.card_id}", method="GET"),
        }
        if order.status is OrderStatus.PENDING:
            links[LINK_CONFIRM_PAYMENT] = Link(href=f"{url}/confirm", method="POST")
            if order.checkout_url:
                links[LINK_PAY] = Link(href=order.checkout_url, method="GET")
        if admin and order.status is OrderStatus.PAID:
            links[LINK_REFUND] = Link(href=f"{API_PREFIX}/admin/orders/{order.id}/refund", method="POST")
        return links

    @staticmethod
    def build_metadata() -> OrderMetadata:
        return OrderMetadata(
            id=read_only(hidden=True),
            currency=choice_field(Currency),
            status=choice_field(OrderStatus).model_copy(update={"readOnly": True}),
            recipients=FieldMetadata(mandatory=True, maxItems=MAX_RECIPIENTS),
        )

    def build_response(self, order: OrderDTO) -> OrderResponse:
        messages = []
        if order.status is OrderStatus.PAID:
            messages.append(Message(type=MessageType.SUCCESS, value="Payment received. Your cards are on their way."))
        elif order.status is OrderStatus.PENDING:
            messages.append(Message(type=MessageType.INFO, value="Waiting for payment."))
        return OrderResponse.of(ORDER_DATA_NAME, order, self.build_metadata(), messages=messages)

    def build_list_response(self, orders: list[OrderDTO]) -> OrderListResponse:
        return OrderListResponse.of(ORDERS_DATA_NAME, orders, self.build_metadata())
