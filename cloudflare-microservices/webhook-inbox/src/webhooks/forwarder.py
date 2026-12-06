"""Relaying a captured event to the inbox's forward_url, and the public-URL rule for that target."""
import ipaddress
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlsplit

import httpx
from wiltech_labs_core import InvalidInputError, default_transport

from webhooks.models import EventModel

TIMEOUT_SECONDS = 10
# The provider's own signature headers travel with the payload, so the target can verify it too.
PASS_THROUGH = ("content-type", "user-agent", "stripe-signature", "x-hub-signature-256", "x-github-event",
                "x-github-delivery", "svix-id", "svix-timestamp", "svix-signature", "x-signature")


@dataclass(frozen=True)
class ForwardResult:
    ok: bool
    status: Optional[int]
    error: Optional[str]


def check_public_url(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise InvalidInputError("forward_url must be an absolute http:// or https:// URL.")
    host = parts.hostname.lower()
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        raise InvalidInputError("forward_url can't be a local address (use a Cloudflare Tunnel hostname).")
    try:
        if not ipaddress.ip_address(host).is_global:
            raise InvalidInputError("forward_url can't be a private or reserved IP address.")
    except ValueError:
        pass


class Forwarder:
    def __init__(self, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        # In a Worker, httpx must send through fetch(): Pyodide has no sockets.
        self._transport = transport or default_transport()

    async def forward(self, url: str, event: EventModel, body: bytes) -> ForwardResult:
        headers = {name: value for name, value in event.headers.items() if name in PASS_THROUGH}
        headers.update({"x-webhook-event-id": event.id, "x-webhook-inbox-id": event.inbox_id})
        try:
            # No redirects: a target that moves must be updated on the inbox, not followed blindly.
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, follow_redirects=False,
                                         transport=self._transport) as client:
                response = await client.request(event.method if event.method in ("POST", "PUT", "PATCH") else "POST",
                                                url, content=body, headers=headers)
        except httpx.TimeoutException:
            return ForwardResult(False, None, f"No answer within {TIMEOUT_SECONDS}s")
        except httpx.HTTPError as exc:
            return ForwardResult(False, None, f"Connection failed: {type(exc).__name__}")
        if 200 <= response.status_code < 300:
            return ForwardResult(True, response.status_code, None)
        return ForwardResult(False, response.status_code, f"Target answered {response.status_code}")
