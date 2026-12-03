from fastapi import APIRouter, Depends, Request
from wiltech_labs_ai import get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import get_config, get_database

from reader.fetcher import PageFetcher
from reader.reader_service import ReaderService
from reader.renderer import BrowserRenderer
from reader.schemas import PageResponse, ReadRequest

DEFAULT_PROVIDERS = ("groq", "cloudflare")

router = APIRouter(prefix="/reads", tags=["web reader"], dependencies=[Depends(require_api_key("web:read"))])


def get_reader_service(request: Request) -> ReaderService:
    account, token = get_config(request, "CF_ACCOUNT_ID"), get_config(request, "CF_BROWSER_API_TOKEN")
    minutes = int(get_config(request, "PAGE_CACHE_MINUTES", "10") or "10")
    return ReaderService(PageFetcher(get_database(request), minutes),
                         BrowserRenderer(account, token) if account and token else None,
                         lambda: get_fallback_ai(request, DEFAULT_PROVIDERS))


@router.post("")
async def read_page(body: ReadRequest, service: ReaderService = Depends(get_reader_service)) -> PageResponse:
    """A page's main content as Markdown, its metadata, its links, or fields you name (format=JSON)."""
    return service.build_response(await service.read(body))
