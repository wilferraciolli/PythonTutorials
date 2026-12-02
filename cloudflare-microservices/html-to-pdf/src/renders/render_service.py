import ipaddress
import logging
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlsplit
from uuid import uuid4

from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import (
    Database, FileStore, InvalidInputError, NotConfiguredError, NotFoundError, StoredFile, TooManyRequestsError,
    UpstreamError,
)
from wiltech_labs_rest import NoMetadata, to_db_datetime, utc_now

from renders.engines import Engine, RenderJob
from renders.schemas import OutputFormat, RenderDTO, RenderRequest, RenderResponse, RunDTO, RunResponse

logger = logging.getLogger(__name__)

CONTENT_TYPES = {OutputFormat.PDF: "application/pdf", OutputFormat.PNG: "image/png", OutputFormat.JPEG: "image/jpeg"}
EXTENSIONS = {OutputFormat.PDF: "pdf", OutputFormat.PNG: "png", OutputFormat.JPEG: "jpg"}


def check_public_url(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise InvalidInputError("url must be an absolute http:// or https:// address.")
    host = parts.hostname.lower()
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        raise InvalidInputError("Local addresses can't be rendered.")
    try:
        if not ipaddress.ip_address(host).is_global:
            raise InvalidInputError("Private and reserved IP addresses can't be rendered.")
    except ValueError:
        pass


class RenderService:
    def __init__(self, engines: list[Engine], db: Database, files: FileStore, base_url: str) -> None:
        self.engines = engines
        self.db = db
        self.files = files
        self.base_url = base_url.rstrip("/")

    async def render(self, request: RenderRequest, caller: ServiceCaller) -> tuple[RenderDTO, bytes, str]:
        if (request.url is None) == (request.html is None):
            raise InvalidInputError("Send either `url` or `html`, not both.")
        if request.url:
            check_public_url(request.url)
        engines = [e for e in self.engines if request.provider is None or e.name == request.provider]
        if not engines:
            raise NotConfiguredError(f"Engine {request.provider} isn't configured" if request.provider else
                                     "No rendering engine is configured: set CF_ACCOUNT_ID + CF_BROWSER_API_TOKEN, "
                                     "or GOTENBERG_URL")
        job = RenderJob(url=request.url, html=request.html, output=request.output, page_size=request.page_size,
                        landscape=request.landscape, print_background=request.print_background,
                        full_page=request.full_page, width=request.width, height=request.height)

        failed, limited = [], 0
        for engine in engines:
            try:
                data = await engine.render(job)
            except TooManyRequestsError:
                limited += 1
                failed.append(engine.name)
                continue
            except UpstreamError as exc:
                logger.warning("render engine %s failed: %s", engine.name, exc.detail)
                failed.append(engine.name)
                continue
            if not data:
                failed.append(engine.name)
                continue
            return await self._store(request, caller, engine.name, data), data, CONTENT_TYPES[request.output]

        if limited == len(engines):
            raise TooManyRequestsError("Every rendering engine is out of allowance. Try again later.", retry_after=3600)
        raise UpstreamError("The rendering engines are unavailable at the moment. Try again shortly.")

    async def _store(self, request: RenderRequest, caller: ServiceCaller, provider: str, data: bytes) -> RenderDTO:
        render_id, now = str(uuid4()), utc_now()
        content_type = CONTENT_TYPES[request.output]
        key = f"renders/{render_id}.{EXTENSIONS[request.output]}"
        expires = now + timedelta(hours=request.expires_in_hours)
        source = request.url or "html"
        if request.delivery.value == "LINK":
            await self.files.put(key, data, content_type)
            await self.db.execute(
                "INSERT INTO renders (id, file_key, content_type, size_bytes, source, provider, owner_key_id, "
                "expires_date, created_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (render_id, key, content_type, len(data), source, provider, caller.key_id, to_db_datetime(expires),
                 to_db_datetime(now)))
        return RenderDTO(id=render_id, file_url=f"{self.base_url}/{key}", content_type=content_type,
                         size_bytes=len(data), source=source, provider=provider, expires_date=expires,
                         created_date=now)

    async def get_file(self, render_id: str, extension: str) -> StoredFile:
        row = await self.db.fetch_one("SELECT * FROM renders WHERE id = ?", (render_id,))
        if row is None or not row["file_key"].endswith(f".{extension}") or \
                row["expires_date"] <= to_db_datetime(utc_now()):
            raise NotFoundError("This file doesn't exist or has expired.")
        stored = await self.files.get(row["file_key"])
        if stored is None:
            raise NotFoundError("This file doesn't exist or has expired.")
        return stored

    async def run(self, now: Optional[datetime] = None) -> RunDTO:
        rows = await self.db.fetch_all("SELECT id, file_key FROM renders WHERE expires_date <= ? LIMIT 200",
                                       (to_db_datetime(now or utc_now()),))
        for row in rows:
            await self.files.delete(row["file_key"])
            await self.db.execute("DELETE FROM renders WHERE id = ?", (row["id"],))
        return RunDTO(removed=len(rows))

    @staticmethod
    def build_response(dto: RenderDTO) -> RenderResponse:
        return RenderResponse.of("render", dto, NoMetadata())

    @staticmethod
    def run_response(dto: RunDTO) -> RunResponse:
        return RunResponse.of("run", dto, NoMetadata())
