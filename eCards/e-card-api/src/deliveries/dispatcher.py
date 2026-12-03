"""
Sends the card emails that are due.

Runs:
- straight after an order is paid (cards set to go "now" leave at once);
- every DISPATCH_INTERVAL_SECONDS in a local uvicorn/Docker run (main.py);
- whenever a scheduler calls `POST /api/jobs/dispatch` (a Cloudflare cron
  trigger, GitHub Actions, the home server's cron...).

Each delivery is claimed (SCHEDULED -> SENDING) before its email goes out,
so overlapping runs never send the same card twice.
"""
import logging
from datetime import datetime
from typing import Optional

from starlette.requests import HTTPConnection
from wiltech_labs_core import EmailSender, get_database
from wiltech_labs_rest import to_db_datetime, utc_now

from card_templates.card_template_repository import CardTemplateRepository
from cards.card_repository import CardRepository
from core.urls import api_base_url, ui_base_url
from deliveries.block_repository import BlockRepository
from deliveries.delivery_repository import DeliveryRepository
from deliveries.emails import card_email
from deliveries.enums import DeliveryStatus
from deliveries.models import DeliveryModel
from media.media_repository import MediaRepository
from media.media_service import media_content_href
from orders.order_repository import OrderRepository

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
BATCH_SIZE = 50


class DeliveryDispatcher:
    def __init__(
        self,
        deliveries: DeliveryRepository,
        orders: OrderRepository,
        cards: CardRepository,
        templates: CardTemplateRepository,
        media: MediaRepository,
        email_sender: EmailSender,
        ui_base: str,
        api_base: str,
        blocks: BlockRepository,
    ) -> None:
        self.blocks = blocks
        self.deliveries = deliveries
        self.orders = orders
        self.cards = cards
        self.templates = templates
        self.media = media
        self.email_sender = email_sender
        self.ui_base = ui_base
        self.api_base = api_base

    async def dispatch_due(self, now: Optional[datetime] = None) -> int:
        """Send every card that is due; returns how many went out."""
        due = await self.deliveries.get_due(to_db_datetime(now or utc_now()), BATCH_SIZE)
        sent = 0
        for delivery in due:
            if not await self.deliveries.claim(delivery.id):
                continue  # another run took it
            order = await self.orders.get_by_id(delivery.order_id)
            if order and await self.blocks.is_blocked(delivery.recipient_email, order.sender_email):
                await self.deliveries.set_status(delivery.id, DeliveryStatus.BLOCKED)
                continue
            try:
                await self.email_sender.send(await self._build_email(delivery))
            except Exception as error:  # noqa: BLE001 - any failure is retried later
                give_up = delivery.attempts + 1 >= MAX_ATTEMPTS
                logger.warning("card delivery %s failed (give_up=%s): %r", delivery.id, give_up, error)
                await self.deliveries.mark_attempt_failed(delivery.id, repr(error), give_up)
                continue
            await self.deliveries.mark_sent(delivery.id, to_db_datetime(utc_now()))
            sent += 1
        return sent

    async def _build_email(self, delivery: DeliveryModel):
        order = await self.orders.get_by_id(delivery.order_id)
        card = await self.cards.get_by_id(delivery.card_id)
        if order is None or card is None:
            raise RuntimeError(f"delivery {delivery.id} refers to a missing order or card")
        template = await self.templates.get_by_id(card.template_id)

        front_image_url = None
        if card.front_media_id:
            media = await self.media.get_by_id(card.front_media_id)
            # Email clients show stills and GIFs, not video.
            if media and media.content_type.startswith("image/"):
                front_image_url = f"{self.api_base}{media_content_href(media.id)}"

        return card_email(
            delivery_id=delivery.id,
            recipient_name=delivery.recipient_name,
            recipient_email=delivery.recipient_email,
            sender_name=order.sender_name,
            sender_email=order.sender_email,
            front_text=card.front_text or (template.text(card.language, "name") if template else "Season's Greetings"),
            personal_message=delivery.personal_message,
            template_config=template.config if template else {},
            front_image_url=front_image_url,
            view_url=f"{self.ui_base}/c/{delivery.view_token}",
            unsubscribe_url=f"{self.ui_base}/c/{delivery.view_token}?unsubscribe=1",
            occasion=template.occasion.value if template else "CHRISTMAS",
            language=card.language,
        )


def build_dispatcher(connection: HTTPConnection, email_sender: EmailSender) -> DeliveryDispatcher:
    db = get_database(connection)
    return DeliveryDispatcher(
        DeliveryRepository(db),
        OrderRepository(db),
        CardRepository(db),
        CardTemplateRepository(db),
        MediaRepository(db),
        email_sender,
        ui_base_url(connection),
        api_base_url(connection),
        BlockRepository(db),
    )
