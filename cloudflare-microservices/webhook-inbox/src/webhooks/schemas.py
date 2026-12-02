from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, LinkedResource, NoMetadata, UtcTimestamp

from webhooks.enums import BodyEncoding, ForwardStatus, Verification


class InboxRequest(BaseModel):
    """Body of `POST /inboxes` and `PUT /inboxes/{id}`."""
    name: str = Field(min_length=1, max_length=100)
    verification: Verification = Verification.NONE
    signing_secret: Optional[str] = Field(None, max_length=500,
                                          description="The provider's webhook secret. On PUT, leave out to keep it.")
    signature_header: Optional[str] = Field(None, max_length=100, description="HMAC_SHA256 only (default X-Signature)")
    forward_url: Optional[str] = Field(None, max_length=2048, description="Relay each event here; leave out to only store")


class InboxDTO(LinkedResource):
    id: str
    name: str
    capture_url: str = Field(description="Give this to the provider. It is the secret: keep it private.")
    verification: Verification
    has_signing_secret: bool
    signature_header: Optional[str] = None
    forward_url: Optional[str] = None
    events: int
    created_date: UtcTimestamp


class EventSummaryDTO(LinkedResource):
    id: str
    inbox_id: str
    received_date: UtcTimestamp
    method: str
    content_type: Optional[str] = None
    size_bytes: int
    signature_valid: Optional[bool] = None
    forward_status: ForwardStatus
    forward_attempts: int
    last_forward_status: Optional[int] = None
    last_forward_error: Optional[str] = None
    next_attempt_date: Optional[UtcTimestamp] = None


class EventDTO(EventSummaryDTO):
    query: Optional[str] = None
    headers: dict[str, str]
    body: str
    body_encoding: BodyEncoding


class RunDTO(BaseModel):
    retried: int
    delivered: int
    failed: int
    gave_up: int


InboxResponse = ApiResponse[InboxDTO, NoMetadata]
InboxListResponse = ApiResponse[list[InboxDTO], NoMetadata]
EventResponse = ApiResponse[EventDTO, NoMetadata]
EventListResponse = ApiResponse[list[EventSummaryDTO], NoMetadata]
RunResponse = ApiResponse[RunDTO, NoMetadata]
