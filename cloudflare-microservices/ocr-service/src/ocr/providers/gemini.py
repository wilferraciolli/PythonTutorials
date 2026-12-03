"""
Google Gemini generateContent with the file inline. Gemini reads PDFs
natively, so a scanned multi-page PDF needs no splitting into images, which
would be too CPU-heavy inside a Worker.

Candidate for wiltech-labs-ai (a "gemini" provider) once a second service needs it.
"""
import base64
import json
import logging
from typing import Optional

import httpx
from wiltech_labs_core import UpstreamError

from ocr.enums import OcrProvider
from ocr.providers.base import IMAGE_TYPES, PDF_TYPE, TRANSCRIBE_PROMPT, OcrInput, OcrOutput, OcrPage, raise_for_status

logger = logging.getLogger(__name__)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Inline data is limited to about 20 MB per request, base64 included.
MAX_INLINE_BYTES = 14 * 1024 * 1024
TIMEOUT_SECONDS = 120


class GeminiOcr:
    provider = OcrProvider.GEMINI

    def __init__(self, api_key: str, model: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.api_key, self.model = api_key, model
        self._transport = transport

    def supports(self, source: OcrInput) -> bool:
        return (source.mime_type in IMAGE_TYPES or source.mime_type == PDF_TYPE) \
            and len(source.content) <= MAX_INLINE_BYTES

    async def read(self, source: OcrInput) -> OcrOutput:
        prompt = (TRANSCRIBE_PROMPT + ' Return JSON: {"pages": [{"page": 1, "text": "..."}]}, one entry per '
                  "page in order (an image is one page).")
        if source.language:
            prompt += f" The text is probably in language '{source.language}'."
        body = {
            "contents": [{"parts": [
                {"inline_data": {"mime_type": source.mime_type, "data": base64.b64encode(source.content).decode()}},
                {"text": prompt},
            ]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
        }
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(GEMINI_URL.format(model=self.model), json=body,
                                             headers={"x-goog-api-key": self.api_key})
        except httpx.HTTPError as exc:
            raise UpstreamError("Could not reach Gemini") from exc
        if response.status_code >= 400:
            logger.warning("Gemini failed (%s): %s", response.status_code, response.text[:300])
        raise_for_status("Gemini", response.status_code, response.headers.get("retry-after"))
        return OcrOutput(model=self.model, pages=self._pages(response.json()))

    @staticmethod
    def _pages(body: dict) -> list[OcrPage]:
        try:
            parts = body["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts)
            pages = json.loads(text)["pages"]
            return [OcrPage(page=int(item.get("page", index + 1)), text=str(item.get("text", "")).strip())
                    for index, item in enumerate(pages)]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            logger.warning("Gemini answer not understood: %s", str(body)[:300])
            raise UpstreamError("Gemini's answer was not in the expected format") from exc
