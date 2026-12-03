from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from transcriptions.enums import SttProvider


class SegmentDTO(BaseModel):
    start: float
    end: float
    text: str


class TranscriptionDTO(BaseModel):
    id: str
    name: str
    size_bytes: int
    sha256: str
    provider: SttProvider
    model: str
    language: Optional[str] = None
    duration: Optional[float] = None
    text: str
    segments: list[SegmentDTO]
    vtt: str
    cached: bool = False
    created_date: UtcTimestamp


TranscriptionResponse = ApiResponse[TranscriptionDTO, NoMetadata]
