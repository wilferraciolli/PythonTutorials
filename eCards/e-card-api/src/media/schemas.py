from typing import Optional

from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    FieldMetadata,
    UtcTimestamp,
)

from media.media_types import MediaKind, MediaStatus


class MediaDTO(CamelLinkedResource):
    """An upload. Its bytes are at `links.content` (public: the id is an unguessable UUID)."""
    id: str
    kind: MediaKind
    content_type: str
    size: int
    original_name: Optional[str] = None
    status: MediaStatus
    created_date: UtcTimestamp


class MediaMetadata(CamelMetadataBase):
    id: FieldMetadata
    kind: FieldMetadata
    status: FieldMetadata
    size: FieldMetadata


MediaResponse = ApiResponse[MediaDTO, MediaMetadata]
MediaListResponse = ApiResponse[list[MediaDTO], MediaMetadata]
