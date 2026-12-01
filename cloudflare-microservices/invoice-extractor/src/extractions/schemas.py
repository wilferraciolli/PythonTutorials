from typing import Any, Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from extractions.enums import DocumentKind


class ExtractionDTO(BaseModel):
    id: str
    kind: DocumentKind
    fields: dict[str, Any] = Field(description="The extracted fields; null where the document doesn't say")
    validated: bool = Field(description="True when the amounts add up (always true without amounts)")
    issues: list[str] = Field(description="What doesn't add up, for a person to review")
    text_source: str = Field(description="TEXT when text was sent, otherwise the OCR provider that read the file")
    text_chars: int
    provider: str
    model: str
    created_date: UtcTimestamp


ExtractionResponse = ApiResponse[ExtractionDTO, NoMetadata]


class KindDTO(BaseModel):
    kind: DocumentKind
    fields: Optional[str] = Field(None, description="The fields returned, as the prompt describes them")


KindListResponse = ApiResponse[list[KindDTO], NoMetadata]
