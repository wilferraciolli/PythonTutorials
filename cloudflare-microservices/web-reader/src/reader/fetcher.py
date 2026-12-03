"""
Fetching pages from the internet, with a D1/SQLite cache (copied from feed-to-json). Only public http(s)
addresses: local or private ones are refused, so the service can't be used to
probe the network it runs in.
"""
import ipaddress
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Awaitable, Callable, Optional
from urllib.parse import urlsplit

import httpx
from wiltech_labs_core import Database, InvalidInputError, UpstreamError
from wiltech_labs_rest import as_utc, to_db_datetime

logger = logging.getLogger(__name__)

MAX_PAGE_BYTES = 5 * 1024 * 1024
TIMEOUT_SECONDS = 15
MAX_REDIRECTS = 5
USER_AGENT = "Mozilla/5.0 (compatible; web-reader/0.1; +self-hosted)"


@dataclass(frozen=True)
class Fetched:
    url: str
    final_url: str
    content_type: str
    body: str
    fetched_date: datetime
    cached: bool


def check_public_url(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise InvalidInputError("The url must be an absolute http:// or https:// address.")
    host = parts.hostname.lower()
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        raise InvalidInputError("Local addresses can't be fetched.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return  # a name: fine (a Worker can only reach the public internet anyway)
    if not address.is_global:
        raise InvalidInputError("Private and reserved IP addresses can't be fetched.")


class PageFetcher:
    def __init__(self, db: Database, cache_minutes: int, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.db = db
        self.cache_minutes = cache_minutes
        self._transport = transport

    async def fetch(self, url: str, now: datetime,
                    loader: Optional[Callable[[str], Awaitable[tuple[str, str, str]]]] = None,
                    cache_prefix: str = "") -> Fetched:
        """
        The page at `url`, from the cache when fresh. `loader` replaces the plain
        download (e.g. Browser Rendering); its results are cached under `cache_prefix + url`.
        """
        check_public_url(url)
        key = cache_prefix + url
        if self.cache_minutes > 0:
            row = await self.db.fetch_one("SELECT * FROM page_cache WHERE url = ?", (key,))
            if row and now - as_utc(datetime.fromisoformat(row["fetched_date"].replace("Z", "+00:00"))) \
                    < timedelta(minutes=self.cache_minutes):
                return Fetched(url, row["final_url"], row["content_type"] or "", row["body"],
                               as_utc(datetime.fromisoformat(row["fetched_date"].replace("Z", "+00:00"))), True)

        body, final_url, content_type = await (loader or self._download)(url)
        if self.cache_minutes > 0:
            await self.db.execute(
                "INSERT INTO page_cache (url, final_url, content_type, body, fetched_date) VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(url) DO UPDATE SET final_url = excluded.final_url, content_type = excluded.content_type, "
                "body = excluded.body, fetched_date = excluded.fetched_date",
                (key, final_url, content_type, body, to_db_datetime(now)))
        return Fetched(url, final_url, content_type, body, now, False)

    async def _download(self, url: str) -> tuple[str, str, str]:
        # Redirects are followed by hand: each hop is checked *before* it is requested,
        # so a public URL can't bounce the service to a private address.
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, follow_redirects=False, transport=self._transport,
                                         headers={"User-Agent": USER_AGENT,
                                                  "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.5"}
                                         ) as client:
                for _ in range(MAX_REDIRECTS + 1):
                    async with client.stream("GET", url) as response:
                        if response.is_redirect:
                            url = str(response.url.join(response.headers.get("location", "")))
                            check_public_url(url)
                            continue
                        if response.status_code >= 400:
                            raise UpstreamError(f"The site answered {response.status_code} for {url}")
                        data = b""
                        async for chunk in response.aiter_bytes():
                            data += chunk
                            if len(data) > MAX_PAGE_BYTES:
                                raise InvalidInputError("The page is larger than 5 MB.")
                        encoding = response.encoding or "utf-8"
                        return (data.decode(encoding, errors="replace"), str(response.url),
                                response.headers.get("content-type", ""))
                raise UpstreamError(f"{url} redirected more than {MAX_REDIRECTS} times")
        except httpx.TimeoutException as exc:
            raise UpstreamError(f"{url} didn't answer within {TIMEOUT_SECONDS}s") from exc
        except httpx.HTTPError as exc:
            raise UpstreamError(f"{url} could not be reached") from exc
