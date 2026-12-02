import logging
import re
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel
from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import (
    Database, FileStore, InvalidInputError, NotConfiguredError, NotFoundError, TooManyRequestsError, UpstreamError,
)
from wiltech_labs_rest import ApiResponse, Link, NoMetadata, UtcTimestamp, to_db_datetime, utc_now

from images.engines import MIME, Engine, Transform
from images.inspect import inspect, strip_jpeg_metadata

logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 15 * 1024 * 1024
# Variants are created by public URLs, so each image gets a bounded number of them.
MAX_VARIANTS_PER_IMAGE = 25
_SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")


class ImageDTO(BaseModel):
    id: str
    filename: str
    format: str
    content_type: str
    width: Optional[int] = None
    height: Optional[int] = None
    size_bytes: int
    metadata_stripped: bool
    original_url: str
    example_url: str
    variants: list[str]
    created_date: UtcTimestamp
    links: dict[str, Link]


ImageResponse = ApiResponse[ImageDTO, NoMetadata]
ImageListResponse = ApiResponse[list[ImageDTO], NoMetadata]


class ImageService:
    def __init__(self, engines: list[Engine], db: Database, files: FileStore, base_url: str) -> None:
        self.engines = engines
        self.db = db
        self.files = files
        self.base_url = base_url.rstrip("/")

    # --- Originals (owner) ---------------------------------------------------

    async def upload(self, caller: ServiceCaller, data: bytes, filename: Optional[str], strip: bool) -> ImageDTO:
        info = inspect(data)
        if info is None:
            raise InvalidInputError("Not a PNG, JPEG, GIF or WebP image.")
        stripped = False
        if strip and info.format == "jpeg":
            cleaned = strip_jpeg_metadata(data)
            stripped, data = cleaned != data, cleaned
        image_id = str(uuid4())
        name = (_SAFE_NAME.sub("_", (filename or "image").rsplit("/", 1)[-1]).strip("._") or "image")[:120]
        await self.files.put(f"images/{image_id}/original", data, info.content_type)
        await self.db.execute(
            "INSERT INTO images (id, filename, format, content_type, width, height, size_bytes, metadata_stripped, "
            "owner_key_id, created_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (image_id, name, info.format, info.content_type, info.width, info.height, len(data), int(stripped),
             caller.key_id, to_db_datetime(utc_now())))
        return await self.get(image_id, caller)

    async def get(self, image_id: str, caller: ServiceCaller) -> ImageDTO:
        return await self._dto(await self._owned(image_id, caller))

    async def list(self, caller: ServiceCaller) -> list[ImageDTO]:
        rows = await self.db.fetch_all("SELECT * FROM images WHERE owner_key_id = ? ORDER BY created_date DESC",
                                       (caller.key_id,))
        return [await self._dto(row) for row in rows]

    async def delete(self, image_id: str, caller: ServiceCaller) -> None:
        await self._owned(image_id, caller)
        for row in await self.db.fetch_all("SELECT spec FROM variants WHERE image_id = ?", (image_id,)):
            await self.files.delete(f"images/{image_id}/{row['spec']}")
        await self.files.delete(f"images/{image_id}/original")
        await self.db.batch([("DELETE FROM variants WHERE image_id = ?", (image_id,)),
                             ("DELETE FROM images WHERE id = ?", (image_id,))])

    # --- Serving (public) ----------------------------------------------------

    async def original(self, image_id: str) -> tuple[bytes, str]:
        row = await self.db.fetch_one("SELECT content_type FROM images WHERE id = ?", (image_id,))
        stored = await self.files.get(f"images/{image_id}/original") if row else None
        if stored is None:
            raise NotFoundError("Image not found.")
        return stored.data, row["content_type"]

    async def variant(self, image_id: str, spec: Transform) -> tuple[bytes, str, bool]:
        """(bytes, content type, made now). Made once per spec, then served from storage."""
        if not spec.width and not spec.height and spec.format == "keep":
            data, content_type = await self.original(image_id)
            return data, content_type, False
        row = await self.db.fetch_one("SELECT format FROM images WHERE id = ?", (image_id,))
        if row is None:
            raise NotFoundError("Image not found.")
        if spec.format == "keep":
            spec = Transform(spec.width, spec.height, spec.fit, "png" if row["format"] == "png" else "jpeg",
                             spec.quality)
        key = f"images/{image_id}/{spec.key()}"
        stored = await self.files.get(key)
        if stored is not None:
            return stored.data, MIME[spec.format], False

        count = await self.db.fetch_one("SELECT COUNT(*) AS n FROM variants WHERE image_id = ?", (image_id,))
        if count["n"] >= MAX_VARIANTS_PER_IMAGE:
            raise TooManyRequestsError(f"This image already has {MAX_VARIANTS_PER_IMAGE} variants; reuse one.",
                                       retry_after=86400)
        if not self.engines:
            raise NotConfiguredError("No transform engine is configured: the Images binding (in a Worker) or "
                                     "IMGPROXY_URL")
        original, _ = await self.original(image_id)
        failed = []
        for engine in self.engines:
            try:
                data = await engine.transform(image_id, original, spec)
            except (UpstreamError, TooManyRequestsError) as exc:
                logger.warning("transform engine %s failed: %s", engine.name, exc.detail)
                failed.append(engine.name)
                continue
            await self.files.put(key, data, MIME[spec.format])
            await self.db.execute(
                "INSERT OR IGNORE INTO variants (image_id, spec, size_bytes, created_date) VALUES (?, ?, ?, ?)",
                (image_id, spec.key(), len(data), to_db_datetime(utc_now())))
            return data, MIME[spec.format], True
        raise UpstreamError(f"The transform engines failed ({', '.join(failed)}). Try again shortly.")

    # --- Helpers -------------------------------------------------------------

    async def _owned(self, image_id: str, caller: ServiceCaller) -> dict:
        row = await self.db.fetch_one("SELECT * FROM images WHERE id = ?", (image_id,))
        if row is None or row["owner_key_id"] != caller.key_id:
            raise NotFoundError("Image not found.")
        return row

    async def _dto(self, row: dict) -> ImageDTO:
        variants = await self.db.fetch_all("SELECT spec FROM variants WHERE image_id = ? ORDER BY created_date",
                                           (row["id"],))
        url = f"{self.base_url}/images/{row['id']}"
        return ImageDTO(
            id=row["id"], filename=row["filename"], format=row["format"], content_type=row["content_type"],
            width=row["width"], height=row["height"], size_bytes=row["size_bytes"],
            metadata_stripped=bool(row["metadata_stripped"]), original_url=f"{url}/original",
            example_url=f"{url}?w=400&format=webp", variants=[v["spec"] for v in variants],
            created_date=row["created_date"],
            links={"self": Link(href=f"/api/images/{row['id']}", method="GET"),
                   "deleteImage": Link(href=f"/api/images/{row['id']}", method="DELETE")},
        )

    @staticmethod
    def response(dto: ImageDTO) -> ImageResponse:
        return ImageResponse.of("image", dto, NoMetadata())

    @staticmethod
    def list_response(dtos: list[ImageDTO]) -> ImageListResponse:
        return ImageListResponse.of("images", dtos, NoMetadata())
