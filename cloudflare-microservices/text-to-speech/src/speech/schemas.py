from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

MAX_TEXT_CHARS = 2000


class Delivery(str, Enum):
    LINK = "LINK"    # the envelope, with audio_url to a stored MP3
    AUDIO = "AUDIO"  # the MP3 itself


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)
    language: str = Field("en", pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    voice: Optional[str] = Field(None, max_length=50, description="Engine-specific; the engine's default when left out")
    provider: Optional[str] = Field(None, pattern=r"^(CLOUDFLARE|OPENAI)$", description="Use only this engine")
    delivery: Delivery = Delivery.LINK


class SpeechDTO(BaseModel):
    audio_url: str
    content_type: str
    size_bytes: int
    characters: int
    language: str
    voice: Optional[str] = None
    provider: str
    model: str
    cached: bool
    created_date: UtcTimestamp


SpeechResponse = ApiResponse[SpeechDTO, NoMetadata]
