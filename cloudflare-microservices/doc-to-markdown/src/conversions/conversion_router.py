from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_database

from conversions.constants import MAX_FILE_BYTES, MAX_TOTAL_BYTES, SCOPE_CONVERT
from conversions.conversion_cache_repository import ConversionCacheRepository
from conversions.conversion_service import ConversionService
from conversions.converters.base import SourceFile
from conversions.converters.factory import get_converters
from conversions.enums import Converter
from conversions.formats import format_for
from conversions.schemas import ConversionListResponse, FormatListResponse

router = APIRouter(prefix="/conversions", tags=["conversions"])


def get_conversion_service(request: Request) -> ConversionService:
    return ConversionService(get_converters(request), ConversionCacheRepository(get_database(request)))


async def read_uploads(files: list[UploadFile]) -> list[SourceFile]:
    """Reads each upload, refusing oversized ones without reading them whole."""
    sources, total = [], 0
    for upload in files:
        content = await upload.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise InvalidInputError(f"{upload.filename} is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.")
        total += len(content)
        if total > MAX_TOTAL_BYTES:
            raise InvalidInputError(f"The files add up to more than {MAX_TOTAL_BYTES // (1024 * 1024)} MB.")
        name = upload.filename or "upload"
        known = format_for(name)
        mime_type = upload.content_type if upload.content_type not in (None, "application/octet-stream") else (
            known.mime_type if known else "application/octet-stream")
        sources.append(SourceFile(name=name, mime_type=mime_type, content=content))
    return sources


@router.post("", dependencies=[Depends(require_api_key(SCOPE_CONVERT))])
async def create_conversion(
        files: Annotated[list[UploadFile], File(description="One or more files (field `files`, repeated)")],
        converter: Annotated[Optional[Converter], Form(description="Force a converter; chosen per file when left out")] = None,
        service: ConversionService = Depends(get_conversion_service),
) -> ConversionListResponse:
    """Converts each file to Markdown. One result per file, in order; a file that fails doesn't fail the rest."""
    return service.build_response(await service.convert(await read_uploads(files), converter))


@router.get("/formats")
async def list_formats(service: ConversionService = Depends(get_conversion_service)) -> FormatListResponse:
    """Every format, who can read it, and whether that converter is configured here. Public."""
    return service.build_formats_response()
