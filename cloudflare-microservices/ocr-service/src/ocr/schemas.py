from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from ocr.enums import OcrProvider


class OcrPageDTO(BaseModel):
    page: int
    text: str


class OcrResultDTO(BaseModel):
    id: str
    name: str
    mime_type: str
    size_bytes: int
    sha256: str
    provider: OcrProvider
    model: str
    pages: list[OcrPageDTO]
    full_text: str = Field(description="Every page's text, separated by a blank line")
    cached: bool = False
    created_date: UtcTimestamp


OcrResultResponse = ApiResponse[OcrResultDTO, NoMetadata]
