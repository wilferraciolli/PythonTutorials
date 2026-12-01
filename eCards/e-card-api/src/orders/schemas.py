import re
from datetime import datetime
from typing import Optional

from pydantic import Field, field_validator
from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    CamelModel,
    FieldMetadata,
    Money,
    UtcTimestamp,
)

from core.money import Currency
from deliveries.enums import DeliveryStatus
from orders.constants import (
    MAX_EMAIL_LENGTH,
    MAX_NAME_LENGTH,
    MAX_PERSONAL_MESSAGE_LENGTH,
    MAX_RECIPIENTS,
)
from orders.enums import OrderStatus

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _check_email(value: str) -> str:
    value = value.strip()
    if not _EMAIL.match(value):
        raise ValueError("must be a valid email address")
    return value.lower()


# --- Requests ---------------------------------------------------------------

class RecipientRequest(CamelModel):
    name: str = Field(min_length=1, max_length=MAX_NAME_LENGTH)
    email: str = Field(max_length=MAX_EMAIL_LENGTH)
    personal_message: Optional[str] = Field(default=None, max_length=MAX_PERSONAL_MESSAGE_LENGTH)

    _email = field_validator("email")(_check_email)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


class OrderCreateRequest(CamelModel):
    """`POST /cards/{id}/checkout`: who gets the card, when, and in which currency."""
    currency: Currency
    sender_name: str = Field(min_length=1, max_length=MAX_NAME_LENGTH)
    sender_email: str = Field(max_length=MAX_EMAIL_LENGTH)
    recipients: list[RecipientRequest] = Field(min_length=1, max_length=MAX_RECIPIENTS)
    # When the cards go out, as an ISO date-time with offset (the UI sends UTC).
    # Missing or in the past: straight after payment.
    send_at: Optional[datetime] = None

    _sender_email = field_validator("sender_email")(_check_email)


# --- DTOs -------------------------------------------------------------------

class OrderRecipientDTO(CamelModel):
    id: str
    name: str
    email: str
    status: DeliveryStatus
    scheduled_at: UtcTimestamp
    sent_at: Optional[UtcTimestamp] = None
    opened_at: Optional[UtcTimestamp] = None


class OrderDTO(CamelLinkedResource):
    id: str
    card_id: str
    card_title: str
    currency: Currency
    unit_amount: Money
    quantity: int
    total_amount: Money
    status: OrderStatus
    sender_name: str
    sender_email: str
    payment_provider: str
    checkout_url: Optional[str] = None
    created_date: UtcTimestamp
    paid_date: Optional[UtcTimestamp] = None
    recipients: list[OrderRecipientDTO]


class OrderMetadata(CamelMetadataBase):
    id: FieldMetadata
    currency: FieldMetadata
    status: FieldMetadata
    recipients: FieldMetadata


OrderResponse = ApiResponse[OrderDTO, OrderMetadata]
OrderListResponse = ApiResponse[list[OrderDTO], OrderMetadata]
