from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, Field
from wiltech_labs_rest import ApiResponse, FieldMetadata, LinkedResource, NoMetadata, UtcTimestamp

from notifications.enums import Channel, DeliveryStatus, NotificationStatus, Priority


def _web_url(value: Optional[str]) -> Optional[str]:
    if value is not None and not value.startswith(("http://", "https://")):
        raise ValueError("must start with http:// or https://")
    return value


class NotificationCreateRequest(BaseModel):
    """Body of `POST /notifications`. Also the `_data` of `GET /notifications/template`."""
    title: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=4000)
    priority: Priority = Priority.NORMAL
    url: Annotated[Optional[str], Field(None, max_length=2048), AfterValidator(_web_url)] = None
    tags: list[Annotated[str, Field(min_length=1, max_length=30)]] = Field(default_factory=list, max_length=5)
    channels: Optional[list[Channel]] = Field(None, description="Only these channels; every configured one when left out")
    dedupe_key: Optional[str] = Field(None, max_length=100, description="Skip if one with this key went out recently")
    dedupe_minutes: int = Field(60, ge=1, le=1440)


class DeliveryDTO(BaseModel):
    channel: Channel
    status: DeliveryStatus
    error: Optional[str] = None


class NotificationDTO(LinkedResource):
    id: str
    title: str
    message: str
    priority: Priority
    url: Optional[str] = None
    tags: list[str]
    dedupe_key: Optional[str] = None
    status: NotificationStatus
    deliveries: list[DeliveryDTO]
    created_date: UtcTimestamp


class ChannelDTO(BaseModel):
    channel: Channel
    configured: bool


class NotificationTemplateMetadata(BaseModel):
    title: FieldMetadata
    message: FieldMetadata
    priority: FieldMetadata
    channels: FieldMetadata


NotificationResponse = ApiResponse[NotificationDTO, NoMetadata]
NotificationListResponse = ApiResponse[list[NotificationDTO], NoMetadata]
NotificationTemplateResponse = ApiResponse[NotificationCreateRequest, NotificationTemplateMetadata]
ChannelListResponse = ApiResponse[list[ChannelDTO], NoMetadata]
