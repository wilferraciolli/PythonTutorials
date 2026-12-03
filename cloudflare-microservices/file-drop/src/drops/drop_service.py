import hashlib
import logging
import re
import secrets
from datetime import datetime, timedelta
from typing import Optional
from uuid import uuid4

from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import AppError, FileStore, InvalidInputError, NotFoundError, StoredFile
from wiltech_labs_rest import API_PREFIX, Link, NoMetadata, utc_now

from drops.drop_repository import DropRepository
from drops.models import DropKind, DropModel
from drops.passwords import check_password, hash_password
from drops.schemas import DropDTO, DropInfoDTO, DropInfoResponse, DropListResponse, DropResponse, RunDTO, RunResponse

logger = logging.getLogger(__name__)

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TEXT_CHARS = 1_000_000
MAX_CLEANUP_PER_RUN = 100
_SAFE_NAME = re.compile(r"[^A-Za-z0-9._ -]+")


class GoneError(AppError):
    status_code = 410


class PasswordRequiredError(AppError):
    status_code = 401


def safe_filename(name: Optional[str], fallback: str) -> str:
    """A name that is safe in a Content-Disposition header: no quotes, slashes or control characters."""
    cleaned = _SAFE_NAME.sub("_", (name or "").rsplit("/", 1)[-1].rsplit("\\", 1)[-1]).strip(" ._")
    return cleaned[:120] or fallback


class DropService:
    def __init__(self, repository: DropRepository, files: FileStore, base_url: str, iterations: int) -> None:
        self.repository = repository
        self.files = files
        self.base_url = base_url.rstrip("/")
        self.iterations = iterations

    # --- Creating (owner) ----------------------------------------------------

    async def create(self, caller: ServiceCaller, *, data: Optional[bytes], filename: Optional[str],
                     content_type: Optional[str], text: Optional[str], expires_in_hours: int,
                     password: Optional[str], burn_after_reading: bool, max_downloads: Optional[int]) -> DropDTO:
        if (data is None) == (text is None):
            raise InvalidInputError("Send either a `file` or `text`, not both.")
        if text is not None:
            if not text.strip():
                raise InvalidInputError("The text is empty.")
            if len(text) > MAX_TEXT_CHARS:
                raise InvalidInputError("The text is longer than 1,000,000 characters.")
            kind, payload = DropKind.TEXT, text.encode()
            name, media = safe_filename(filename, "paste.txt"), "text/plain; charset=utf-8"
        else:
            if not data:
                raise InvalidInputError("The file is empty.")
            kind, payload = DropKind.FILE, data
            name, media = safe_filename(filename, "file"), content_type or "application/octet-stream"

        now = utc_now()
        drop = DropModel(
            id=str(uuid4()), token=secrets.token_urlsafe(24), kind=kind, filename=name, content_type=media,
            size_bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(),
            password_hash=hash_password(password, self.iterations) if password else None,
            burn_after_reading=burn_after_reading, max_downloads=1 if burn_after_reading else max_downloads,
            expires_date=now + timedelta(hours=expires_in_hours), owner_key_id=caller.key_id, created_date=now,
        )
        # Content first: a row never points at a file that isn't there.
        await self.files.put(self._key(drop), payload, media)
        return self.to_dto(await self.repository.create(drop))

    async def list(self, caller: ServiceCaller) -> list[DropDTO]:
        return [self.to_dto(d) for d in await self.repository.list_by_owner(caller.key_id)]

    async def delete(self, drop_id: str, caller: ServiceCaller) -> None:
        drop = await self.repository.get_by_id(drop_id)
        if drop is None or drop.owner_key_id != caller.key_id:
            raise NotFoundError("Drop not found.")
        await self._remove(drop)

    # --- Sharing (public) ----------------------------------------------------

    async def info(self, token: str) -> DropInfoDTO:
        drop = await self._live(token, utc_now())
        left = None if drop.max_downloads is None else drop.max_downloads - drop.download_count
        return DropInfoDTO(kind=drop.kind, filename=drop.filename, content_type=drop.content_type,
                           size_bytes=drop.size_bytes, password_protected=drop.password_hash is not None,
                           burn_after_reading=drop.burn_after_reading, downloads_left=left,
                           expires_date=drop.expires_date)

    async def download(self, token: str, password: Optional[str]) -> tuple[DropModel, StoredFile]:
        now = utc_now()
        drop = await self._live(token, now)
        if drop.password_hash is not None:
            if not password:
                raise PasswordRequiredError("This drop needs a password.")
            if not check_password(password, drop.password_hash):
                raise PasswordRequiredError("Wrong password.")
        if await self.repository.claim_download(drop.id, now) is None:
            raise GoneError("This drop has already been downloaded or has expired.")
        stored = await self.files.get(self._key(drop))
        if stored is None:
            logger.error("drop %s has no content in the file store", drop.id)
            raise GoneError("This drop's content is no longer available.")
        if drop.burn_after_reading:
            await self._remove(drop)  # read once: the content is gone now
        return drop, stored

    async def _live(self, token: str, now: datetime) -> DropModel:
        drop = await self.repository.get_by_token(token)
        if drop is None:
            raise NotFoundError("Unknown link.")
        used_up = drop.max_downloads is not None and drop.download_count >= drop.max_downloads
        if drop.expires_date <= now or used_up:
            raise GoneError("This drop has expired or been used up.")
        return drop

    # --- Cleanup (cron or POST /runs) ----------------------------------------

    async def run(self, now: Optional[datetime] = None) -> RunDTO:
        finished = await self.repository.expired_or_used_up(now or utc_now(), MAX_CLEANUP_PER_RUN)
        for drop in finished:
            await self._remove(drop)
        return RunDTO(removed=len(finished))

    async def _remove(self, drop: DropModel) -> None:
        await self.files.delete(self._key(drop))
        await self.repository.delete(drop.id)

    @staticmethod
    def _key(drop: DropModel) -> str:
        return f"drops/{drop.id}"

    # --- Shaping -------------------------------------------------------------

    def to_dto(self, drop: DropModel) -> DropDTO:
        return DropDTO(
            id=drop.id, kind=drop.kind, filename=drop.filename, content_type=drop.content_type,
            size_bytes=drop.size_bytes, sha256=drop.sha256, share_url=f"{self.base_url}/d/{drop.token}",
            password_protected=drop.password_hash is not None, burn_after_reading=drop.burn_after_reading,
            max_downloads=drop.max_downloads, download_count=drop.download_count,
            expires_date=drop.expires_date, created_date=drop.created_date,
            links={"deleteDrop": Link(href=f"{API_PREFIX}/drops/{drop.id}", method="DELETE"),
                   "info": Link(href=f"{self.base_url}/d/{drop.token}/info", method="GET")},
        )

    @staticmethod
    def drop_response(dto: DropDTO) -> DropResponse:
        return DropResponse.of("drop", dto, NoMetadata())

    @staticmethod
    def drop_list_response(dtos: list[DropDTO]) -> DropListResponse:
        return DropListResponse.of("drops", dtos, NoMetadata(),
                                   meta_links={"createDrop": Link(href=f"{API_PREFIX}/drops", method="POST")})

    @staticmethod
    def info_response(dto: DropInfoDTO) -> DropInfoResponse:
        return DropInfoResponse.of("dropInfo", dto, NoMetadata())

    @staticmethod
    def run_response(dto: RunDTO) -> RunResponse:
        return RunResponse.of("run", dto, NoMetadata())
