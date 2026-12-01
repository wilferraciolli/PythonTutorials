from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_database

from ocr.constants import MAX_FILE_BYTES, SCOPE_OCR
from ocr.enums import OcrProvider
from ocr.ocr_cache_repository import OcrCacheRepository
from ocr.ocr_service import OcrService
from ocr.providers.base import OcrInput
from ocr.providers.factory import get_ocr_backends
from ocr.schemas import OcrResultResponse

router = APIRouter(prefix="/ocr", tags=["ocr"])

# Browsers sometimes send these generic types; the file name tells us more.
_BY_EXTENSION = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                 "webp": "image/webp", "gif": "image/gif", "bmp": "image/bmp", "tif": "image/tiff",
                 "tiff": "image/tiff"}


def get_ocr_service(request: Request) -> OcrService:
    return OcrService(get_ocr_backends(request), OcrCacheRepository(get_database(request)))


@router.post("", dependencies=[Depends(require_api_key(SCOPE_OCR))])
async def read_text(
        file: Annotated[UploadFile, File(description="A PDF or an image")],
        provider: Annotated[Optional[OcrProvider], Form(description="Use only this provider")] = None,
        language: Annotated[Optional[str], Form(pattern=r"^[a-z]{2}$", description="ISO 639-1 hint, e.g. en")] = None,
        service: OcrService = Depends(get_ocr_service),
) -> OcrResultResponse:
    """The text of a PDF or image, page by page."""
    content = await file.read(MAX_FILE_BYTES + 1)
    if len(content) > MAX_FILE_BYTES:
        raise InvalidInputError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.")
    if not content:
        raise InvalidInputError("The file is empty.")
    name = file.filename or "upload"
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    mime_type = _BY_EXTENSION.get(extension) or file.content_type or "application/octet-stream"
    source = OcrInput(name=name, mime_type=mime_type, content=content, language=language)
    return service.build_response(await service.read(source, provider))
