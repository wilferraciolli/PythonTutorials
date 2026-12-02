"""
Rendering engines: a real headless Chromium turns a URL or HTML into a PDF or an image.

- BrowserRenderingEngine: Cloudflare Browser Rendering REST API (/pdf, /screenshot).
  Free plan: about 10 browser-minutes a day.
- GotenbergEngine: Gotenberg (https://gotenberg.dev) on the home server, through a
  Cloudflare Tunnel. No quota; also prints Office files, which this service doesn't expose yet.
"""
import logging
from dataclasses import dataclass
from typing import Optional, Protocol

import httpx
from wiltech_labs_core import TooManyRequestsError, UpstreamError

from renders.schemas import OutputFormat, PageSize

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 90
PAPER_INCHES = {PageSize.A4: (8.27, 11.69), PageSize.A3: (11.69, 16.54), PageSize.LETTER: (8.5, 11.0),
                PageSize.LEGAL: (8.5, 14.0)}


@dataclass(frozen=True)
class RenderJob:
    url: Optional[str]
    html: Optional[str]
    output: OutputFormat
    page_size: PageSize
    landscape: bool
    print_background: bool
    full_page: bool
    width: int
    height: int


class Engine(Protocol):
    name: str

    async def render(self, job: RenderJob) -> bytes: ...


def _check(name: str, response: httpx.Response) -> None:
    if response.status_code == 429:
        raise TooManyRequestsError(f"{name}: rendering allowance used up", retry_after=3600)
    if response.status_code >= 400:
        logger.warning("%s failed (%s): %s", name, response.status_code, response.text[:300])
        raise UpstreamError(f"{name} returned {response.status_code}")
    if response.headers.get("content-type", "").startswith("application/json"):
        raise UpstreamError(f"{name} answered JSON instead of a file")


class BrowserRenderingEngine:
    name = "CLOUDFLARE"

    def __init__(self, account_id: str, api_token: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._base = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/browser-rendering"
        self._headers = {"Authorization": f"Bearer {api_token}"}
        self._transport = transport

    async def render(self, job: RenderJob) -> bytes:
        body: dict = {"url": job.url} if job.url else {"html": job.html}
        body["viewport"] = {"width": job.width, "height": job.height}
        if job.output == OutputFormat.PDF:
            endpoint = "pdf"
            body["pdfOptions"] = {"format": job.page_size.value.lower(), "landscape": job.landscape,
                                  "printBackground": job.print_background}
        else:
            endpoint = "screenshot"
            body["screenshotOptions"] = {"fullPage": job.full_page, "type": job.output.value.lower()}
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(f"{self._base}/{endpoint}", headers=self._headers, json=body)
        except httpx.HTTPError as exc:
            raise UpstreamError("Browser Rendering could not be reached") from exc
        _check("Browser Rendering", response)
        return response.content


class GotenbergEngine:
    name = "GOTENBERG"

    def __init__(self, base_url: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._base = base_url.rstrip("/")
        self._transport = transport

    async def render(self, job: RenderJob) -> bytes:
        kind = "convert" if job.output == OutputFormat.PDF else "screenshot"
        source = "url" if job.url else "html"
        data: dict = {"url": job.url} if job.url else {}
        files = {"files": ("index.html", (job.html or "").encode(), "text/html")} if job.html else None
        if job.output == OutputFormat.PDF:
            width, height = PAPER_INCHES[job.page_size]
            data.update({"paperWidth": str(width), "paperHeight": str(height),
                         "landscape": str(job.landscape).lower(), "printBackground": str(job.print_background).lower()})
        else:
            data.update({"width": str(job.width), "height": str(job.height), "clip": str(not job.full_page).lower(),
                         "format": job.output.value.lower()})
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(f"{self._base}/forms/chromium/{kind}/{source}", data=data, files=files)
        except httpx.HTTPError as exc:
            raise UpstreamError("Gotenberg could not be reached") from exc
        _check("Gotenberg", response)
        return response.content
