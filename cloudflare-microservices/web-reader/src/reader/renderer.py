"""
Cloudflare Browser Rendering's REST API (/browser-rendering/content): a real
headless Chrome loads the page, runs its JavaScript, and returns the final
HTML. Free plan: about 10 browser-minutes a day, so it is opt-in per request.
"""
import logging
from typing import Optional

import httpx
from wiltech_labs_core import TooManyRequestsError, UpstreamError

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 60


class BrowserRenderer:
    def __init__(self, account_id: str, api_token: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/browser-rendering/content"
        self._headers = {"Authorization": f"Bearer {api_token}"}
        self._transport = transport

    async def render(self, url: str) -> tuple[str, str, str]:
        """(html, final url, content type), the same shape as a plain download."""
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, headers=self._headers,
                                             json={"url": url, "gotoOptions": {"waitUntil": "networkidle0"}})
        except httpx.HTTPError as exc:
            raise UpstreamError("Browser Rendering could not be reached") from exc
        if response.status_code == 429:
            raise TooManyRequestsError("Browser Rendering's daily allowance is used up", retry_after=3600)
        if response.status_code >= 400:
            logger.warning("Browser Rendering failed (%s): %s", response.status_code, response.text[:300])
            raise UpstreamError(f"Browser Rendering returned {response.status_code}")
        body = response.json()
        if not body.get("success") or not isinstance(body.get("result"), str):
            raise UpstreamError("Browser Rendering could not render the page")
        return body["result"], url, "text/html"
