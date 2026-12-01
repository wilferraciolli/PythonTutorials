from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from core.money import Currency
from orders.enums import OrderStatus


class OrderModel(BaseModel):
    id: str
    owner_key: str
    card_id: str
    currency: Currency
    unit_amount_minor: int
    quantity: int
    total_amount_minor: int
    status: OrderStatus
    sender_name: str
    sender_email: str
    payment_provider: str
    payment_ref: Optional[str] = None
    payment_intent: Optional[str] = None
    checkout_url: Optional[str] = None
    created_date: UtcDateTime
    paid_date: Optional[UtcDateTime] = None
