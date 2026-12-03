from dataclasses import dataclass
from typing import Optional, Protocol

from wiltech_labs_core import TooManyRequestsError, UpstreamError

from ocr.enums import OcrProvider

IMAGE_TYPES = frozenset({"image/png", "image/jpeg", "image/webp", "image/gif", "image/bmp", "image/tiff"})
PDF_TYPE = "application/pdf"

TRANSCRIBE_PROMPT = (
    "Transcribe all text in this document exactly as written, in reading order. Keep line breaks and "
    "the original language. Do not translate, summarise, describe images or add commentary. If there "
    "is no text, return an empty result."
)


@dataclass(frozen=True)
class OcrInput:
    name: str
    mime_type: str
    content: bytes
    language: Optional[str] = None  # ISO 639-1 hint, e.g. "en", "pt"


@dataclass(frozen=True)
class OcrPage:
    page: int
    text: str


@dataclass(frozen=True)
class OcrOutput:
    model: str
    pages: list[OcrPage]


class OcrBackend(Protocol):
    """
    One OCR provider. `supports` says whether it can read the file at all;
    `read` raises TooManyRequestsError on a rate limit and UpstreamError on
    any other failure, so the service can move on to the next provider.
    """
    provider: OcrProvider

    def supports(self, source: OcrInput) -> bool: ...

    async def read(self, source: OcrInput) -> OcrOutput: ...


def raise_for_status(name: str, status: int, retry_after: Optional[str] = None) -> None:
    """Shared mapping of a provider's HTTP status to our errors."""
    if status == 429:
        seconds = int(retry_after) if retry_after and retry_after.isdigit() else None
        raise TooManyRequestsError(f"{name} rate limit reached", retry_after=seconds)
    if status >= 400:
        raise UpstreamError(f"{name} returned {status}")
