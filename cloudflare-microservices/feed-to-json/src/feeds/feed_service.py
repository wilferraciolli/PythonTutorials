import asyncio
from datetime import datetime, timezone
from typing import Optional

from wiltech_labs_core import AppError, InvalidInputError, UpstreamError
from wiltech_labs_rest import Message, MessageType, NoMetadata, utc_now

from feeds.fetcher import FeedFetcher
from feeds.parsing import Feed, Item, discover_feed_url, parse
from feeds.schemas import FeedDTO, FeedResponse, ItemDTO, MergedDTO, MergedResponse, MergeRequest, SourceDTO

_OLDEST = datetime.min.replace(tzinfo=timezone.utc)


class FeedService:
    def __init__(self, fetcher: FeedFetcher) -> None:
        self.fetcher = fetcher

    async def read(self, url: str, limit: int, q: Optional[str]) -> FeedDTO:
        now = utc_now()
        fetched = await self.fetcher.fetch(url, now)
        feed = parse(fetched.body)
        if feed is None:
            # Probably the site's home page: follow its <link rel="alternate"> to the feed.
            feed_url = discover_feed_url(fetched.body, fetched.final_url)
            if feed_url is None:
                raise InvalidInputError("No feed found at that address, and the page doesn't link to one.")
            fetched = await self.fetcher.fetch(feed_url, now)
            feed = parse(fetched.body)
            if feed is None:
                raise InvalidInputError(f"The page links to {feed_url}, but that isn't a readable feed.")

        items = self._select(feed.items, limit, q)
        return FeedDTO(url=url, feed_url=fetched.final_url, title=feed.title, site_url=feed.site_url,
                       description=feed.description, format=feed.format, items=[self._item(i) for i in items],
                       fetched_date=fetched.fetched_date, cached=fetched.cached)

    async def merge(self, request: MergeRequest) -> tuple[MergedDTO, list[Message]]:
        urls = list(dict.fromkeys(request.urls))
        results = await asyncio.gather(*(self.read(url, 200, request.q) for url in urls), return_exceptions=True)

        sources, items = [], []
        for url, result in zip(urls, results):
            if isinstance(result, AppError):
                sources.append(SourceDTO(url=url, items=0, error=result.detail))
            elif isinstance(result, Exception):
                raise result
            else:
                sources.append(SourceDTO(url=url, title=result.title, items=len(result.items)))
                items += [item.model_copy(update={"feed_title": result.title}) for item in result.items]

        if all(source.error for source in sources):
            raise UpstreamError("None of the feeds could be read: " + "; ".join(s.error for s in sources))
        # Newest first across every feed; the same link from two feeds appears once.
        seen, merged = set(), []
        for item in sorted(items, key=lambda i: i.published or _OLDEST, reverse=True):
            key = item.url or f"{item.feed_title}:{item.id}"
            if key not in seen:
                seen.add(key)
                merged.append(item)
        messages = [Message(type=MessageType.WARNING, value=f"{sum(1 for s in sources if s.error)} of "
                                                            f"{len(sources)} feeds failed; see `sources`.")] \
            if any(s.error for s in sources) else []
        return MergedDTO(sources=sources, items=merged[:request.limit]), messages

    @staticmethod
    def _select(items: list[Item], limit: int, q: Optional[str]) -> list[Item]:
        if q:
            needle = q.lower()
            items = [i for i in items if needle in i.title.lower() or needle in i.summary.lower()
                     or any(needle in tag.lower() for tag in i.tags)]
        return sorted(items, key=lambda i: i.published or _OLDEST, reverse=True)[:limit]

    @staticmethod
    def _item(item: Item) -> ItemDTO:
        return ItemDTO(id=item.id, title=item.title, url=item.url, summary=item.summary, author=item.author,
                       published=item.published, image=item.image, tags=item.tags)

    @staticmethod
    def build_feed_response(dto: FeedDTO) -> FeedResponse:
        messages = [Message(type=MessageType.INFO, value="Served from cache.")] if dto.cached else []
        return FeedResponse.of("feed", dto, NoMetadata(), messages=messages)

    @staticmethod
    def build_merged_response(result: tuple[MergedDTO, list[Message]]) -> MergedResponse:
        dto, messages = result
        return MergedResponse.of("merged", dto, NoMetadata(), messages=messages)
