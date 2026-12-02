from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from media.media_types import MediaKind, MediaStatus


class MediaAssetModel(BaseModel):
    id: str
    owner_key: str
    kind: MediaKind
    content_type: str
    size: int
    file_key: str
    original_name: Optional[str] = None
    status: MediaStatus = MediaStatus.ACTIVE
    created_date: UtcDateTime
