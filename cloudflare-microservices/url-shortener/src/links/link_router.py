from fastapi import APIRouter, Depends, Query, Request, Response
from wiltech_labs_auth import ServiceCaller, require_api_key
from wiltech_labs_core import get_config, get_database

from links.click_repository import ClickRepository
from links.constants import PAGE_SIZE_DEFAULT, PAGE_SIZE_MAX, SCOPE_READ, SCOPE_WRITE, STATS_DAYS_DEFAULT, STATS_DAYS_MAX
from links.link_repository import LinkRepository
from links.link_service import LinkService
from links.qr_codes import QR_BORDER_DEFAULT, QR_BORDER_MAX, QR_SCALE_DEFAULT, QR_SCALE_MAX, QrFormat, qr_response
from links.schemas import (
    LinkCreateRequest,
    LinkListResponse,
    LinkResponse,
    LinkStatsResponse,
    LinkTemplateResponse,
    LinkUpdateRequest,
)

# Managed by apps with an API key (X-Api-Key). The redirect itself is public
# and lives in redirects/.
router = APIRouter(prefix="/links", tags=["links"])


def short_url_base(request: Request) -> str:
    """SHORT_URL_BASE (e.g. a custom domain like https://go.example.com), else this server's own address."""
    return get_config(request, "SHORT_URL_BASE") or str(request.base_url)


def get_link_service(request: Request) -> LinkService:
    db = get_database(request)
    return LinkService(LinkRepository(db), ClickRepository(db), short_url_base(request))


@router.post("", status_code=201)
async def create_link(
        body: LinkCreateRequest,
        caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
        service: LinkService = Depends(get_link_service),
) -> LinkResponse:
    return service.build_response(await service.create(body, caller))


@router.get("")
async def list_links(
        limit: int = Query(PAGE_SIZE_DEFAULT, ge=1, le=PAGE_SIZE_MAX),
        offset: int = Query(0, ge=0),
        caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
        service: LinkService = Depends(get_link_service),
) -> LinkListResponse:
    links, has_more = await service.list(caller, limit, offset)
    return service.build_list_response(links, has_more, limit, offset)


@router.get("/template", dependencies=[Depends(require_api_key(SCOPE_WRITE))])
async def get_link_template(service: LinkService = Depends(get_link_service)) -> LinkTemplateResponse:
    return service.build_template_response()


@router.get("/{link_id}")
async def get_link(
        link_id: str,
        caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
        service: LinkService = Depends(get_link_service),
) -> LinkResponse:
    return service.build_response(await service.get(link_id, caller))


@router.put("/{link_id}")
async def update_link(
        link_id: str,
        body: LinkUpdateRequest,
        caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
        service: LinkService = Depends(get_link_service),
) -> LinkResponse:
    return service.build_response(await service.update(link_id, body, caller))


@router.delete("/{link_id}", status_code=204)
async def delete_link(
        link_id: str,
        caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
        service: LinkService = Depends(get_link_service),
) -> Response:
    await service.delete(link_id, caller)
    return Response(status_code=204)


@router.get(
    "/{link_id}/qr-code",
    response_class=Response,
    responses={200: {"content": {"image/png": {}, "image/svg+xml": {}}, "description": "The QR code image"}},
)
async def get_link_qr_code(
        link_id: str,
        format: QrFormat = Query(QrFormat.PNG, description="png or svg"),
        scale: int = Query(QR_SCALE_DEFAULT, ge=1, le=QR_SCALE_MAX, description="Pixels per module"),
        border: int = Query(QR_BORDER_DEFAULT, ge=0, le=QR_BORDER_MAX, description="Quiet zone, in modules"),
        download: bool = Query(False, description="Save as a file instead of showing inline"),
        caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
        service: LinkService = Depends(get_link_service),
) -> Response:
    """A QR code that opens the short URL, so scans are counted in the link's stats."""
    return qr_response(await service.qr_code(link_id, caller, format, scale, border), download)


@router.get("/{link_id}/stats")
async def get_link_stats(
        link_id: str,
        days: int = Query(STATS_DAYS_DEFAULT, ge=1, le=STATS_DAYS_MAX),
        caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
        service: LinkService = Depends(get_link_service),
) -> LinkStatsResponse:
    """Clicks per day (zeros included), plus top countries, referrers and devices."""
    return service.build_stats_response(await service.stats(link_id, caller, days))
