from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from deliveries.enums import DeliveryStatus


class DeliveryModel(BaseModel):
    id: str
    order_id: str
    card_id: str
    recipient_name: str
    recipient_email: str
    personal_message: Optional[str] = None
    scheduled_at: UtcDateTime
    sent_at: Optional[UtcDateTime] = None
    opened_at: Optional[UtcDateTime] = None
    status: DeliveryStatus
    view_token: str
    attempts: int = 0
    last_error: Optional[str] = None


class ReplyModel(BaseModel):
    id: str
    delivery_id: str
    message: str
    created_date: UtcDateTime
