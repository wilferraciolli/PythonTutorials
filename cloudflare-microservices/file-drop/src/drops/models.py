from enum import Enum
from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime


class DropKind(str, Enum):
    FILE = "FILE"
    TEXT = "TEXT"


class DropModel(BaseModel):
    """A `drops` row."""
    id: str
    token: str
    kind: DropKind
    filename: str
    content_type: str
    size_bytes: int
    sha256: str
    password_hash: Optional[str] = None
    burn_after_reading: bool
    max_downloads: Optional[int] = None
    download_count: int = 0
    expires_date: UtcDateTime
    owner_key_id: str
    created_date: UtcDateTime
