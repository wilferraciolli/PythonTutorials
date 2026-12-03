from dataclasses import dataclass, field
from typing import Optional, Protocol

import httpx
from wiltech_labs_core import TooManyRequestsError, UpstreamError

from notifications.enums import Channel, Priority

TIMEOUT_SECONDS = 10


@dataclass(frozen=True)
class Note:
    """What every channel sends, in its own format."""
    id: str
    title: str
    message: str
    priority: Priority = Priority.NORMAL
    url: Optional[str] = None
    tags: list[str] = field(default_factory=list)


class Sender(Protocol):
    """One channel. `send` raises UpstreamError (or TooManyRequestsError) when the channel refuses."""
    channel: Channel

    async def send(self, note: Note) -> None: ...


async def post(name: str, url: str, transport: Optional[httpx.AsyncBaseTransport], **kwargs) -> httpx.Response:
    """POST with the shared timeout and error mapping. Never puts the URL (which may hold a token) in errors."""
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=transport) as client:
            response = await client.post(url, **kwargs)
    except httpx.HTTPError as exc:
        raise UpstreamError(f"{name} could not be reached") from exc
    if response.status_code == 429:
        retry = response.headers.get("retry-after")
        raise TooManyRequestsError(f"{name} rate limit reached",
                                   retry_after=int(float(retry)) if retry and retry.replace(".", "", 1).isdigit() else None)
    if response.status_code >= 400:
        raise UpstreamError(f"{name} returned {response.status_code}: {response.text[:200]}")
    return response
