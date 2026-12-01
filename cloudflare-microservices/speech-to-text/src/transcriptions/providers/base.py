from dataclasses import dataclass, field
from typing import Optional, Protocol

from transcriptions.enums import SttProvider


@dataclass(frozen=True)
class Audio:
    name: str
    mime_type: str
    content: bytes
    language: Optional[str] = None  # ISO 639-1; detected when None


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    text: str


@dataclass(frozen=True)
class Transcript:
    model: str
    text: str
    language: Optional[str] = None
    duration: Optional[float] = None
    segments: list[Segment] = field(default_factory=list)


class Transcriber(Protocol):
    """
    One speech-to-text provider. `read` raises TooManyRequestsError on a rate
    limit and UpstreamError on any other failure, so the next provider can be tried.
    """
    provider: SttProvider
    max_bytes: int

    async def transcribe(self, audio: Audio) -> Transcript: ...
