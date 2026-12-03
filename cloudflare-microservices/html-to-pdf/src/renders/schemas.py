from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp


class OutputFormat(str, Enum):
    PDF = "PDF"
    PNG = "PNG"
    JPEG = "JPEG"


class PageSize(str, Enum):
    A4 = "A4"
    A3 = "A3"
    LETTER = "LETTER"
    LEGAL = "LEGAL"


class Delivery(str, Enum):
    LINK = "LINK"  # stored; the envelope with file_url
    FILE = "FILE"  # the PDF/image itself


class RenderRequest(BaseModel):
    url: Optional[str] = Field(None, max_length=2048, description="A public page to render")
    html: Optional[str] = Field(None, max_length=2_000_000, description="Or HTML to render (e.g. an invoice template)")
    output: OutputFormat = OutputFormat.PDF
    page_size: PageSize = PageSize.A4
    landscape: bool = False
    print_background: bool = True
    full_page: bool = Field(True, description="Screenshots: the whole page, not just the viewport")
    width: int = Field(1280, ge=320, le=3840, description="Viewport width in pixels")
    height: int = Field(800, ge=240, le=2160, description="Viewport height in pixels")
    expires_in_hours: int = Field(24, ge=1, le=720, description="How long the link works (LINK delivery)")
    delivery: Delivery = Delivery.LINK
    provider: Optional[str] = Field(None, pattern=r"^(CLOUDFLARE|GOTENBERG)$")


class RenderDTO(BaseModel):
    id: str
    file_url: str
    content_type: str
    size_bytes: int
    source: str
    provider: str
    expires_date: UtcTimestamp
    created_date: UtcTimestamp


class RunDTO(BaseModel):
    removed: int


RenderResponse = ApiResponse[RenderDTO, NoMetadata]
RunResponse = ApiResponse[RunDTO, NoMetadata]
