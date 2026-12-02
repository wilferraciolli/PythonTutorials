from typing import Optional
from uuid import uuid4

from wiltech_labs_core import (
    ConflictError,
    FileStore,
    InvalidInputError,
    NotFoundError,
    StoredFile,
    TooManyRequestsError,
)
from wiltech_labs_rest import (
    API_PREFIX,
    FieldMetadata,
    Link,
    choice_field,
    read_only,
    utc_now,
)

from core.limits import MAX_UPLOADS_PER_DAY, day_ago
from media.constants import (
    LINK_CONTENT,
    LINK_DELETE_MEDIA,
    LINK_REMOVE_MEDIA,
    LINK_SELF,
    LINK_UPLOAD_MEDIA,
    MEDIA_DATA_NAME,
    MEDIA_LIST_DATA_NAME,
)
from media.media_repository import MediaRepository
from media.media_types import (
    MAX_UPLOAD_BYTES,
    MediaKind,
    MediaStatus,
    classify,
    extension,
    UploadPurpose,
    sniff_content_type,
)
from media.models import MediaAssetModel
from media.schemas import MediaDTO, MediaListResponse, MediaMetadata, MediaResponse


def media_content_href(media_id: str) -> str:
    return f"{API_PREFIX}/media/{media_id}/content"


class MediaService:
    """Pictures and animations people put on their cards."""

    def __init__(self, repository: MediaRepository, files: FileStore) -> None:
        self.repository = repository
        self.files = files

    async def upload(
        self,
        owner_key: str,
        data: bytes,
        original_name: Optional[str],
        purpose: UploadPurpose = UploadPurpose.PICTURE,
    ) -> MediaDTO:
        if not data:
            raise InvalidInputError("The file is empty.")
        if len(data) > MAX_UPLOAD_BYTES:
            raise InvalidInputError(f"Files can be at most {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")

        if await self.repository.count_since(owner_key, day_ago()) >= MAX_UPLOADS_PER_DAY:
            raise TooManyRequestsError("That's a lot of uploads for one day. Please try again tomorrow.")

        content_type = sniff_content_type(data, purpose)
        if content_type is None:
            raise InvalidInputError(
                "Upload an MP3, M4A, OGG, WAV or WebM audio file."
                if purpose is UploadPurpose.AUDIO
                else "Upload a JPG, PNG, GIF, WebP, MP4 or WebM file."
            )

        media_id = str(uuid4())
        file_key = f"media/{media_id}.{extension(content_type)}"
        await self.files.put(file_key, data, content_type)

        model = await self.repository.create(MediaAssetModel(
            id=media_id,
            owner_key=owner_key,
            kind=classify(data, content_type),
            content_type=content_type,
            size=len(data),
            file_key=file_key,
            original_name=(original_name or "")[:200] or None,
            created_date=utc_now(),
        ))
        return self.to_dto(model)

    async def get_mine(self, owner_key: str) -> list[MediaDTO]:
        return [self.to_dto(model) for model in await self.repository.get_by_owner(owner_key)]

    async def get_content(self, media_id: str) -> StoredFile:
        model = await self.repository.get_by_id(media_id)
        # A removed upload is gone for everyone, even with its link.
        stored = await self.files.get(model.file_key) if model and model.status is MediaStatus.ACTIVE else None
        if stored is None:
            raise NotFoundError("Media not found")
        return stored

    async def delete(self, owner_key: str, media_id: str) -> bool:
        model = await self.repository.get_by_id(media_id)
        if model is None or model.owner_key != owner_key:
            return False
        if await self.repository.is_in_use(media_id):
            raise ConflictError("This picture is used on a card; remove it from the card first.")
        await self.repository.delete(media_id)
        await self.files.delete(model.file_key)
        return True

    # --- moderation (admins) --------------------------------------------------

    async def get_recent_for_admin(self, limit: int = 120) -> list[MediaDTO]:
        return [self.to_dto(model, admin=True) for model in await self.repository.get_recent(limit)]

    async def remove(self, media_id: str) -> Optional[MediaDTO]:
        """Take an upload down: it vanishes from every card and its URL stops working."""
        model = await self.repository.get_by_id(media_id)
        if model is None:
            return None
        await self.repository.set_status(media_id, MediaStatus.REMOVED)
        updated = await self.repository.get_by_id(media_id)
        return self.to_dto(updated, admin=True) if updated else None

    @staticmethod
    def to_dto(model: MediaAssetModel, admin: bool = False) -> MediaDTO:
        return MediaDTO(
            id=model.id,
            kind=model.kind,
            content_type=model.content_type,
            size=model.size,
            original_name=model.original_name,
            status=model.status,
            created_date=model.created_date,
            links=MediaService.build_links(model, admin),
        )

    @staticmethod
    def build_links(model: MediaAssetModel, admin: bool) -> dict[str, Link]:
        links = {
            LINK_SELF: Link(href=f"{API_PREFIX}/media/{model.id}", method="GET"),
            LINK_CONTENT: Link(href=media_content_href(model.id), method="GET"),
        }
        if admin:
            if model.status is MediaStatus.ACTIVE:
                links[LINK_REMOVE_MEDIA] = Link(href=f"{API_PREFIX}/admin/media/{model.id}/remove", method="POST")
        else:
            links[LINK_DELETE_MEDIA] = Link(href=f"{API_PREFIX}/media/{model.id}", method="DELETE")
        return links

    @staticmethod
    def build_metadata() -> MediaMetadata:
        return MediaMetadata(
            id=read_only(hidden=True),
            kind=choice_field(MediaKind),
            status=choice_field(MediaStatus).model_copy(update={"readOnly": True}),
            size=FieldMetadata(readOnly=True, max=MAX_UPLOAD_BYTES),
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {LINK_UPLOAD_MEDIA: Link(href=f"{API_PREFIX}/media", method="POST")}

    def build_response(self, media: MediaDTO) -> MediaResponse:
        return MediaResponse.of(MEDIA_DATA_NAME, media, self.build_metadata(), self.build_meta_links())

    def build_list_response(self, media: list[MediaDTO]) -> MediaListResponse:
        return MediaListResponse.of(MEDIA_LIST_DATA_NAME, media, self.build_metadata(), self.build_meta_links())
