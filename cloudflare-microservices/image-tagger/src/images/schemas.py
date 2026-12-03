from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp


class VisionAnswer(BaseModel):
    """What the model must return; validated before anything is trusted."""
    model_config = ConfigDict(extra="ignore")

    caption: str = Field(min_length=1, max_length=500)
    alt_text: str = Field(min_length=1, max_length=300)
    tags: list[str] = Field(default_factory=list)
    objects: list[str] = Field(default_factory=list)
    text_in_image: Optional[str] = None
    nsfw: bool
    nsfw_reason: Optional[str] = None

    @field_validator("tags", "objects")
    @classmethod
    def clean(cls, values: list[str]) -> list[str]:
        cleaned = [str(v).strip().lower() for v in values if str(v).strip()]
        return list(dict.fromkeys(cleaned))[:20]

    @field_validator("text_in_image", "nsfw_reason")
    @classmethod
    def blank_is_none(cls, value: Optional[str]) -> Optional[str]:
        return value.strip() or None if isinstance(value, str) else value


class ImageAnalysisDTO(BaseModel):
    name: str
    mime_type: str
    size_bytes: int
    sha256: str
    caption: str = Field(description="One sentence describing the image")
    alt_text: str = Field(description="Short, for the alt attribute")
    tags: list[str]
    objects: list[str]
    text_in_image: Optional[str] = None
    nsfw: bool = Field(description="Nudity, sexual content, graphic violence or gore")
    nsfw_reason: Optional[str] = None
    provider: str
    model: str
    language: str
    cached: bool = False
    created_date: UtcTimestamp


ImageAnalysisResponse = ApiResponse[ImageAnalysisDTO, NoMetadata]
