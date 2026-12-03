import json
from typing import Optional

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from webhooks.enums import BodyEncoding, ForwardStatus, Verification


class InboxModel(BaseModel):
    id: str
    name: str
    token: str
    verification: Verification
    signing_secret: Optional[str] = None
    signature_header: Optional[str] = None
    forward_url: Optional[str] = None
    owner_key_id: str
    created_date: UtcDateTime


class EventModel(BaseModel):
    id: str
    inbox_id: str
    received_date: UtcDateTime
    method: str
    query: Optional[str] = None
    headers: dict[str, str]
    content_type: Optional[str] = None
    body: str
    body_encoding: BodyEncoding
    size_bytes: int
    signature_valid: Optional[bool] = None
    forward_status: ForwardStatus
    forward_attempts: int = 0
    next_attempt_date: Optional[UtcDateTime] = None
    last_forward_status: Optional[int] = None
    last_forward_error: Optional[str] = None

    @field_validator("headers", mode="before")
    @classmethod
    def from_json(cls, value):
        return json.loads(value) if isinstance(value, str) else value
