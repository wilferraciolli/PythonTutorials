from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Header, Request, Response, UploadFile
from wiltech_labs_auth import ServiceCaller, require_api_key
from wiltech_labs_core import InvalidInputError

from drops.drop_service import MAX_FILE_BYTES, DropService
from drops.factory import build_drop_service
from drops.models import DropKind
from drops.schemas import DropInfoResponse, DropListResponse, DropResponse, RunResponse

api = APIRouter(prefix="/drops", tags=["drops"])
# Public and at the root, so share links stay short: /d/{token}. The token is the secret.
share = APIRouter(tags=["share links"])


def get_drop_service(request: Request) -> DropService:
    return build_drop_service(request, str(request.base_url))


@api.post("", status_code=201)
async def create_drop(
        file: Annotated[Optional[UploadFile], File(description="A file (up to 20 MB)")] = None,
        text: Annotated[Optional[str], Form(description="Or text to paste")] = None,
        filename: Annotated[Optional[str], Form(max_length=200)] = None,
        expires_in_hours: Annotated[int, Form(ge=1, le=720)] = 24,
        password: Annotated[Optional[str], Form(min_length=4, max_length=200)] = None,
        burn_after_reading: Annotated[bool, Form()] = False,
        max_downloads: Annotated[Optional[int], Form(ge=1, le=10_000)] = None,
        caller: ServiceCaller = Depends(require_api_key("drops:write")),
        service: DropService = Depends(get_drop_service),
) -> DropResponse:
    data = name = content_type = None
    if file is not None:
        data = await file.read(MAX_FILE_BYTES + 1)
        if len(data) > MAX_FILE_BYTES:
            raise InvalidInputError("The file is larger than 20 MB.")
        name, content_type = filename or file.filename, file.content_type
    dto = await service.create(caller, data=data, filename=name if file else filename, content_type=content_type,
                               text=text, expires_in_hours=expires_in_hours, password=password,
                               burn_after_reading=burn_after_reading, max_downloads=max_downloads)
    return service.drop_response(dto)


@api.get("")
async def list_drops(caller: ServiceCaller = Depends(require_api_key("drops:write")),
                     service: DropService = Depends(get_drop_service)) -> DropListResponse:
    return service.drop_list_response(await service.list(caller))


@api.delete("/{drop_id}", status_code=204)
async def delete_drop(drop_id: str, caller: ServiceCaller = Depends(require_api_key("drops:write")),
                      service: DropService = Depends(get_drop_service)) -> Response:
    await service.delete(drop_id, caller)
    return Response(status_code=204)


@api.post("/runs", dependencies=[Depends(require_api_key("drops:run"))])
async def run_cleanup(service: DropService = Depends(get_drop_service)) -> RunResponse:
    """Deletes expired and used-up drops. The Worker's cron does this every hour."""
    return service.run_response(await service.run())


@share.get("/d/{token}/info")
async def drop_info(token: str, service: DropService = Depends(get_drop_service)) -> DropInfoResponse:
    """Name, size and rules, without downloading (doesn't use up a burn-after-reading drop)."""
    return service.info_response(await service.info(token))


async def _download(token: str, password: Optional[str], service: DropService) -> Response:
    drop, stored = await service.download(token, password)
    disposition = "inline" if drop.kind == DropKind.TEXT else "attachment"
    return Response(stored.data, media_type=drop.content_type, headers={
        "Content-Disposition": f'{disposition}; filename="{drop.filename}"',
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        # An uploaded HTML or SVG file must not run as a page on this origin.
        "Content-Security-Policy": "sandbox",
    })


@share.get("/d/{token}")
async def download(token: str, x_drop_password: Annotated[Optional[str], Header()] = None,
                   service: DropService = Depends(get_drop_service)) -> Response:
    """The file (attachment) or the paste (plain text). Password in the X-Drop-Password header."""
    return await _download(token, x_drop_password, service)


@share.post("/d/{token}")
async def download_with_form(token: str, password: Annotated[Optional[str], Form()] = None,
                             service: DropService = Depends(get_drop_service)) -> Response:
    """The same, with the password as a form field (what a browser form sends)."""
    return await _download(token, password, service)
