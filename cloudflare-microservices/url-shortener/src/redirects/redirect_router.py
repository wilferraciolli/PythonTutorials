from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse

from links.link_router import get_link_service
from links.link_service import LinkService
from links.visitors import visitor_from_headers

# Public and at the root (`/{code}`, not under /api), so short URLs stay short.
# Mounted last in main.py: /api/..., /docs and /openapi.json match first.
router = APIRouter(tags=["redirects"])


@router.get(
    "/{code}",
    response_class=RedirectResponse,
    status_code=302,
    responses={404: {"description": "No such short link"}, 410: {"description": "The link has expired"}},
)
async def follow_short_link(
        code: str,
        request: Request,
        service: LinkService = Depends(get_link_service),
) -> RedirectResponse:
    """
    302, not 301: browsers cache a 301 for good, so later clicks would skip
    the counter and a changed destination would never be seen.
    """
    url = await service.follow(code, visitor_from_headers(request.headers))
    return RedirectResponse(url, status_code=302, headers={"Cache-Control": "no-store"})
