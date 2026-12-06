"""
Fetching feeds from the internet, with a D1/SQLite cache. Only public http(s)
addresses: local or private ones are refused, so the service can't be used to
probe the network it runs in.
"""
import ipaddress
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlsplit

import httpx
from wiltech_labs_core import Database, InvalidInputError, UpstreamError, default_transport
from wiltech_labs_rest import as_utc, to_db_datetime

logger = logging.getLogger(__name__)

MAX_FEED_BYTES = 5 * 1024 * 1024
TIMEOUT_SECONDS = 15
MAX_REDIRECTS = 5
USER_AGENT = "feed-to-json/0.1 (+self-hosted)"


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


class FeedFetcher:
    def __init__(self, db: Database, cache_minutes: int, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.db = db
        self.cache_minutes = cache_minutes
        # In a Worker, httpx must send through fetch(): Pyodide has no sockets.
        self._transport = transport or default_transport()

    async def fetch(self, url: str, now: datetime) -> Fetched:
        check_public_url(url)
        if self.cache_minutes > 0:
            row = await self.db.fetch_one("SELECT * FROM feed_cache WHERE url = ?", (url,))
            if row and now - as_utc(datetime.fromisoformat(row["fetched_date"].replace("Z", "+00:00"))) \
                    < timedelta(minutes=self.cache_minutes):
                return Fetched(url, row["final_url"], row["content_type"] or "", row["body"],
                               as_utc(datetime.fromisoformat(row["fetched_date"].replace("Z", "+00:00"))), True)

        body, final_url, content_type = await self._download(url)
        if self.cache_minutes > 0:
            await self.db.execute(
                "INSERT INTO feed_cache (url, final_url, content_type, body, fetched_date) VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(url) DO UPDATE SET final_url = excluded.final_url, content_type = excluded.content_type, "
                "body = excluded.body, fetched_date = excluded.fetched_date",
                (url, final_url, content_type, body, to_db_datetime(now)))
        return Fetched(url, final_url, content_type, body, now, False)

    async def _download(self, url: str) -> tuple[str, str, str]:
        # Redirects are followed by hand: each hop is checked *before* it is requested,
        # so a public URL can't bounce the service to a private address.
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, follow_redirects=False, transport=self._transport,
                                         headers={"User-Agent": USER_AGENT,
                                                  "Accept": "application/rss+xml, application/atom+xml, "
                                                            "application/feed+json, application/xml, text/html;q=0.8"}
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
                            if len(data) > MAX_FEED_BYTES:
                                raise InvalidInputError("The feed is larger than 5 MB.")
                        encoding = response.encoding or "utf-8"
                        return (data.decode(encoding, errors="replace"), str(response.url),
                                response.headers.get("content-type", ""))
                raise UpstreamError(f"{url} redirected more than {MAX_REDIRECTS} times")
        except httpx.TimeoutException as exc:
            raise UpstreamError(f"{url} didn't answer within {TIMEOUT_SECONDS}s") from exc
        except httpx.HTTPError as exc:
            raise UpstreamError(f"{url} could not be reached") from exc
