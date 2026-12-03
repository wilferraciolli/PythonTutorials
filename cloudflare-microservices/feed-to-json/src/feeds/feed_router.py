from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import get_config, get_database

from feeds.feed_service import FeedService
from feeds.fetcher import FeedFetcher
from feeds.schemas import FeedResponse, MergedResponse, MergeRequest

router = APIRouter(prefix="/feeds", tags=["feeds"], dependencies=[Depends(require_api_key("feeds:read"))])


def get_feed_service(request: Request) -> FeedService:
    minutes = int(get_config(request, "FEED_CACHE_MINUTES", "15") or "15")
    return FeedService(FeedFetcher(get_database(request), minutes))


@router.get("")
async def read_feed(
        url: str = Query(description="A feed URL, or a site's URL (its feed is found from the page)"),
        limit: int = Query(50, ge=1, le=200),
        q: Optional[str] = Query(None, max_length=100, description="Only items containing this text"),
        service: FeedService = Depends(get_feed_service),
) -> FeedResponse:
    """One feed as normalised JSON, newest first."""
    return service.build_feed_response(await service.read(url, limit, q))


@router.post("/merge")
async def merge_feeds(body: MergeRequest, service: FeedService = Depends(get_feed_service)) -> MergedResponse:
    """Up to 10 feeds as one newest-first list. A feed that fails doesn't fail the rest."""
    return service.build_merged_response(await service.merge(body))
