from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from conversions.enums import ConversionStatus, Converter


class ConversionDTO(BaseModel):
    """One uploaded file's result."""
    name: str
    mime_type: str
    size_bytes: int
    sha256: str
    status: ConversionStatus
    converter: Optional[Converter] = Field(None, description="Who converted it; null when no converter could")
    markdown: Optional[str] = None
    tokens: Optional[int] = Field(None, description="Token count reported by Cloudflare")
    error: Optional[str] = None
    cached: bool = False
    created_date: UtcTimestamp


class FormatDTO(BaseModel):
    extension: str
    mime_type: str
    converters: list[Converter] = Field(description="Converters that read this format, preferred first")
    available: bool = Field(description="Whether a converter for it is configured here")
    note: Optional[str] = None


ConversionListResponse = ApiResponse[list[ConversionDTO], NoMetadata]
FormatListResponse = ApiResponse[list[FormatDTO], NoMetadata]
