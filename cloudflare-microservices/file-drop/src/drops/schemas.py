from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, LinkedResource, NoMetadata, UtcTimestamp

from drops.models import DropKind


class DropDTO(LinkedResource):
    """What the owner sees."""
    id: str
    kind: DropKind
    filename: str
    content_type: str
    size_bytes: int
    sha256: str
    share_url: str = Field(description="Give this out. Anyone with it can download (plus the password, if set).")
    password_protected: bool
    burn_after_reading: bool
    max_downloads: Optional[int] = None
    download_count: int
    expires_date: UtcTimestamp
    created_date: UtcTimestamp


class DropInfoDTO(BaseModel):
    """What anyone with the link sees before downloading. Opening this doesn't count as a download."""
    kind: DropKind
    filename: str
    content_type: str
    size_bytes: int
    password_protected: bool
    burn_after_reading: bool
    downloads_left: Optional[int] = None
    expires_date: UtcTimestamp


class RunDTO(BaseModel):
    removed: int


DropResponse = ApiResponse[DropDTO, NoMetadata]
DropListResponse = ApiResponse[list[DropDTO], NoMetadata]
DropInfoResponse = ApiResponse[DropInfoDTO, NoMetadata]
RunResponse = ApiResponse[RunDTO, NoMetadata]
