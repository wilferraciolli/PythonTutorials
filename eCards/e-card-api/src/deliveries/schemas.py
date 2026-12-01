from typing import Optional

from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    CamelModel,
    FieldMetadata,
    UtcTimestamp,
)

from deliveries.enums import DeliveryStatus


class ReplyDTO(CamelModel):
    id: str
    message: str
    created_date: UtcTimestamp


class DeliveryDTO(CamelLinkedResource):
    """One card sent to one person, as the sender sees it on their dashboard."""
    id: str
    order_id: str
    card_id: str
    card_title: str
    recipient_name: str
    recipient_email: str
    personal_message: Optional[str] = None
    status: DeliveryStatus
    scheduled_at: UtcTimestamp
    sent_at: Optional[UtcTimestamp] = None
    opened_at: Optional[UtcTimestamp] = None
    # The recipient's secret link, so the sender can preview or re-share it.
    view_path: str
    replies: list[ReplyDTO]


class DeliveryMetadata(CamelMetadataBase):
    id: FieldMetadata
    status: FieldMetadata


DeliveryResponse = ApiResponse[DeliveryDTO, DeliveryMetadata]
DeliveryListResponse = ApiResponse[list[DeliveryDTO], DeliveryMetadata]
