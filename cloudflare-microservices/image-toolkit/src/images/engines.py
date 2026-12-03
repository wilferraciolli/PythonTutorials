"""
Transform engines: the pixel work never happens in Python (Pillow in a
Worker would blow the CPU limit on anything but thumbnails).

- CloudflareImagesEngine: the Images binding in a Worker
  (env.IMAGES.input(stream).transform(...).output(...)). Worker-only.
- ImgproxyEngine: imgproxy (https://imgproxy.net) on the home server. It
  fetches the original from this service's own /images/{id}/original URL,
  through signed imgproxy URLs (IMGPROXY_KEY / IMGPROXY_SALT).
"""
import base64
import hashlib
import hmac
import logging
from dataclasses import dataclass
from typing import Any, Optional, Protocol

import httpx
from wiltech_labs_core import TooManyRequestsError, UpstreamError

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 30
MIME = {"webp": "image/webp", "avif": "image/avif", "jpeg": "image/jpeg", "png": "image/png"}


@dataclass(frozen=True)
class Transform:
    width: Optional[int]
    height: Optional[int]
    fit: str              # cover, contain, scale-down
    format: str           # webp, avif, jpeg, png
    quality: int

    def key(self) -> str:
        return f"w{self.width or 0}-h{self.height or 0}-{self.fit}-q{self.quality}.{self.format}"


class Engine(Protocol):
    name: str

    async def transform(self, image_id: str, original: bytes, spec: Transform) -> bytes: ...


class CloudflareImagesEngine:
    name = "CLOUDFLARE"

    def __init__(self, binding: Any) -> None:
        self._images = binding

    async def transform(self, image_id: str, original: bytes, spec: Transform) -> bytes:
        from js import Object, Response, Uint8Array  # only exists inside a Worker
        from pyodide.ffi import to_js

        options = {"fit": spec.fit}
        if spec.width:
            options["width"] = spec.width
        if spec.height:
            options["height"] = spec.height
        try:
            stream = Response.new(Uint8Array.new(original)).body
            result = await (self._images.input(stream)
                            .transform(to_js(options, dict_converter=Object.fromEntries))
                            .output(to_js({"format": MIME[spec.format], "quality": spec.quality},
                                          dict_converter=Object.fromEntries)))
            buffer = await result.response().arrayBuffer()
        except Exception as exc:  # a JS error from the binding (including the monthly free limit)
            logger.warning("Images binding failed: %r", exc)
            raise UpstreamError("Cloudflare Images could not transform the image") from exc
        return bytes(buffer.to_py())


class ImgproxyEngine:
    name = "IMGPROXY"
    _FIT = {"cover": "fill", "contain": "fit", "scale-down": "fit"}

    def __init__(self, base_url: str, source_base_url: str, key: Optional[str], salt: Optional[str],
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._base = base_url.rstrip("/")
        self._source = source_base_url.rstrip("/")
        self._key = bytes.fromhex(key) if key else None
        self._salt = bytes.fromhex(salt) if salt else None
        self._transport = transport

    def path_for(self, image_id: str, spec: Transform) -> str:
        source = base64.urlsafe_b64encode(f"{self._source}/images/{image_id}/original".encode()).decode().rstrip("=")
        enlarge = "0" if spec.fit == "scale-down" else "1"
        path = (f"/rs:{self._FIT[spec.fit]}:{spec.width or 0}:{spec.height or 0}:{enlarge}"
                f"/q:{spec.quality}/{source}.{spec.format}")
        if self._key and self._salt:
            digest = hmac.new(self._key, self._salt + path.encode(), hashlib.sha256).digest()
            return "/" + base64.urlsafe_b64encode(digest).decode().rstrip("=") + path
        return "/insecure" + path

    async def transform(self, image_id: str, original: bytes, spec: Transform) -> bytes:
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.get(self._base + self.path_for(image_id, spec))
        except httpx.HTTPError as exc:
            raise UpstreamError("imgproxy could not be reached") from exc
        if response.status_code == 429:
            raise TooManyRequestsError("imgproxy is busy", retry_after=30)
        if response.status_code >= 400:
            logger.warning("imgproxy failed (%s): %s", response.status_code, response.text[:200])
            raise UpstreamError(f"imgproxy returned {response.status_code}")
        return response.content
