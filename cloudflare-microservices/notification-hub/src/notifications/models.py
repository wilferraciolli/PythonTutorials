import json
from typing import Optional

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from notifications.enums import Channel, DeliveryStatus, NotificationStatus, Priority


class DeliveryModel(BaseModel):
    channel: Channel
    status: DeliveryStatus
    error: Optional[str] = None


class NotificationModel(BaseModel):
    """A `notifications` row. `tags` and `deliveries` are stored as JSON."""
    id: str
    title: str
    message: str
    priority: Priority
    url: Optional[str] = None
    tags: list[str]
    dedupe_key: Optional[str] = None
    status: NotificationStatus
    deliveries: list[DeliveryModel]
    sender_key_id: str
    created_date: UtcDateTime

    @field_validator("tags", "deliveries", mode="before")
    @classmethod
    def from_json(cls, value):
        return json.loads(value) if isinstance(value, str) else value
