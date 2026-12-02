from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Request,
    Response,
    UploadFile,
)
from wiltech_labs_core import get_database, get_file_store

from media.media_repository import MediaRepository
from media.media_service import MediaService
from media.media_types import MAX_UPLOAD_BYTES, UploadPurpose
from media.schemas import MediaListResponse, MediaResponse
from users.owner import Owner, get_owner

router = APIRouter(prefix="/media", tags=["media"])


def get_media_service(request: Request) -> MediaService:
    return MediaService(MediaRepository(get_database(request)), get_file_store(request))


@router.post("", status_code=201)
async def upload_media(
    file: UploadFile = File(...),
    purpose: UploadPurpose = UploadPurpose.PICTURE,
    owner: Owner = Depends(get_owner),
    service: MediaService = Depends(get_media_service),
) -> MediaResponse:
    # Read one byte past the limit so an oversized file is refused without
    # holding all of it in memory.
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    media = await service.upload(owner.key, data, file.filename, purpose)
    return service.build_response(media)


@router.get("")
async def get_my_media(
    owner: Owner = Depends(get_owner),
    service: MediaService = Depends(get_media_service),
) -> MediaListResponse:
    return service.build_list_response(await service.get_mine(owner.key))


@router.get("/{media_id}/content")
async def get_media_content(
    media_id: str,
    service: MediaService = Depends(get_media_service),
) -> Response:
    """
    Public: the card viewer and the email both show these. The id is a
    random UUID, so it can't be guessed.
    """
    stored = await service.get_content(media_id)
    return Response(
        content=stored.data,
        media_type=stored.content_type,
        headers={
            "Cache-Control": "public, max-age=31536000, immutable",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.delete("/{media_id}", status_code=204)
async def delete_media(
    media_id: str,
    owner: Owner = Depends(get_owner),
    service: MediaService = Depends(get_media_service),
) -> Response:
    if not await service.delete(owner.key, media_id):
        raise HTTPException(status_code=404, detail="Media not found")
    return Response(status_code=204)
