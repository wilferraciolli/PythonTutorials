"""
The OCR service (step 5) over HTTP, with an API key: service-to-service
composition. On Cloudflare both Workers can also be connected with a Service
Binding; OCR_SERVICE_URL then points at it and nothing else changes.
"""
import logging
from dataclasses import dataclass
from typing import Optional

import httpx
from wiltech_labs_core import InvalidInputError, TooManyRequestsError, UpstreamError

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 150


@dataclass(frozen=True)
class OcrText:
    text: str
    provider: str


class OcrClient:
    def __init__(self, base_url: str, api_key: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = base_url.rstrip("/") + "/api/ocr"
        self._headers = {"X-Api-Key": api_key}
        self._transport = transport

    async def read(self, name: str, mime_type: str, content: bytes) -> OcrText:
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, headers=self._headers,
                                             files={"file": (name, content, mime_type)})
        except httpx.HTTPError as exc:
            logger.warning("OCR service unreachable: %r", exc)
            raise UpstreamError("The OCR service is unreachable") from exc

        detail = self._detail(response)
        if response.status_code == 422:
            raise InvalidInputError(f"OCR: {detail}")  # e.g. no provider can read this file type
        if response.status_code == 429:
            retry = response.headers.get("retry-after")
            raise TooManyRequestsError(f"OCR: {detail}", retry_after=int(retry) if retry and retry.isdigit() else None)
        if response.status_code >= 400:
            logger.warning("OCR service failed (%s): %s", response.status_code, detail)
            raise UpstreamError(f"The OCR service returned {response.status_code}")

        result = response.json()["_data"]["ocrResult"]
        return OcrText(text=result["full_text"], provider=result["provider"])

    @staticmethod
    def _detail(response: httpx.Response) -> str:
        try:
            detail = response.json().get("detail")
            return detail if isinstance(detail, str) else str(detail)
        except ValueError:
            return response.text[:200]
