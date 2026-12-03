"""
OCR.space: a classic OCR engine (no LLM, so it never "improves" the text).
Free key; the free tier takes files up to 1 MB and PDFs up to 3 pages.

Candidate for wiltech-labs-ai once a second service needs it.
"""
import logging
from typing import Optional

import httpx
from wiltech_labs_core import UpstreamError

from ocr.enums import OcrProvider
from ocr.providers.base import IMAGE_TYPES, PDF_TYPE, OcrInput, OcrOutput, OcrPage, raise_for_status

logger = logging.getLogger(__name__)

OCRSPACE_URL = "https://api.ocr.space/parse/image"
FREE_MAX_BYTES = 1024 * 1024
ENGINE = "2"  # engine 2: better on photos and mixed layouts, detects the language itself
TIMEOUT_SECONDS = 90

_FILETYPES = {"application/pdf": "PDF", "image/png": "PNG", "image/jpeg": "JPG", "image/gif": "GIF",
              "image/bmp": "BMP", "image/tiff": "TIF", "image/webp": "WEBP"}


class OcrSpaceOcr:
    provider = OcrProvider.OCRSPACE

    def __init__(self, api_key: str, max_bytes: int = FREE_MAX_BYTES,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.api_key, self.max_bytes = api_key, max_bytes
        self._transport = transport

    def supports(self, source: OcrInput) -> bool:
        return (source.mime_type in IMAGE_TYPES or source.mime_type == PDF_TYPE) \
            and len(source.content) <= self.max_bytes

    async def read(self, source: OcrInput) -> OcrOutput:
        form = {"OCREngine": ENGINE, "scale": "true", "isOverlayRequired": "false",
                "filetype": _FILETYPES.get(source.mime_type, "PNG")}
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(
                    OCRSPACE_URL, headers={"apikey": self.api_key}, data=form,
                    files={"file": (source.name, source.content, source.mime_type)})
        except httpx.HTTPError as exc:
            raise UpstreamError("Could not reach OCR.space") from exc
        raise_for_status("OCR.space", response.status_code, response.headers.get("retry-after"))

        body = response.json()
        if body.get("IsErroredOnProcessing") or not body.get("ParsedResults"):
            logger.warning("OCR.space failed: %s", str(body.get("ErrorMessage"))[:300])
            raise UpstreamError("OCR.space could not read the file")
        # One ParsedResult per page.
        pages = [OcrPage(page=index + 1, text=(result.get("ParsedText") or "").strip())
                 for index, result in enumerate(body["ParsedResults"])]
        return OcrOutput(model=f"ocrspace-engine-{ENGINE}", pages=pages)
