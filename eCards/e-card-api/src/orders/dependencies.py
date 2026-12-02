from fastapi import Depends, Request
from wiltech_labs_core import EmailSender, get_database

from card_templates.card_template_repository import CardTemplateRepository
from cards.card_repository import CardRepository
from core.emails import get_app_email_sender
from core.urls import ui_base_url
from deliveries.block_repository import BlockRepository
from deliveries.delivery_repository import DeliveryRepository
from deliveries.dispatcher import build_dispatcher
from orders.order_repository import OrderRepository
from orders.order_service import OrderService
from orders.payments import PaymentGateway, get_payment_gateway


def get_order_service(
    request: Request,
    gateway: PaymentGateway = Depends(get_payment_gateway),
    email_sender: EmailSender = Depends(get_app_email_sender),
) -> OrderService:
    db = get_database(request)
    return OrderService(
        OrderRepository(db),
        DeliveryRepository(db),
        CardRepository(db),
        CardTemplateRepository(db),
        gateway,
        email_sender,
        build_dispatcher(request, email_sender),
        ui_base_url(request),
        BlockRepository(db),
    )
