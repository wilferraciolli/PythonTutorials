from typing import Annotated, Optional

from pydantic import BaseModel, Field, field_validator
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from text.constants import (
    MAX_KEYWORDS,
    MAX_LABEL_LENGTH,
    MAX_LABELS,
    MAX_TEXT_LENGTH,
    SUMMARY_WORDS_DEFAULT,
    SUMMARY_WORDS_MAX,
    SUMMARY_WORDS_MIN,
)
from text.enums import EntityType, PiiType, Sentiment, SummaryStyle

InputText = Annotated[str, Field(min_length=1, max_length=MAX_TEXT_LENGTH)]


# --- Requests -----------------------------------------------------------------

class SummaryRequest(BaseModel):
    text: InputText
    style: SummaryStyle = SummaryStyle.PARAGRAPH
    max_words: int = Field(SUMMARY_WORDS_DEFAULT, ge=SUMMARY_WORDS_MIN, le=SUMMARY_WORDS_MAX)


class SentimentRequest(BaseModel):
    text: InputText


class ClassificationRequest(BaseModel):
    text: InputText
    labels: list[Annotated[str, Field(min_length=1, max_length=MAX_LABEL_LENGTH)]] = Field(
        min_length=2, max_length=MAX_LABELS, description="The labels to choose from")
    multi_label: bool = Field(False, description="Return every label that applies, not just the best one")

    @field_validator("labels")
    @classmethod
    def labels_are_unique(cls, labels: list[str]) -> list[str]:
        cleaned = [label.strip() for label in labels]
        if len({label.lower() for label in cleaned}) != len(cleaned):
            raise ValueError("labels must be unique (case-insensitive)")
        return cleaned


class RedactionRequest(BaseModel):
    text: InputText
    use_llm: bool = Field(True, description="Also find names, addresses and ID numbers with the LLM")
    types: Optional[list[PiiType]] = Field(None, description="Only these types; all when left out")


class EntitiesRequest(BaseModel):
    text: InputText


class KeywordsRequest(BaseModel):
    text: InputText
    max_keywords: int = Field(10, ge=1, le=MAX_KEYWORDS)


# --- DTOs ---------------------------------------------------------------------

class AnalysisDTO(BaseModel):
    """Who answered, for every result."""
    provider: str = Field(description="groq, cloudflare, local, or regex when no LLM was used")
    model: Optional[str] = None
    created_date: UtcTimestamp


class SummaryDTO(AnalysisDTO):
    style: SummaryStyle
    summary: str
    bullets: Optional[list[str]] = None


class SentimentDTO(AnalysisDTO):
    label: Sentiment
    score: float = Field(description="-1 very negative ... 1 very positive")


class LabelScoreDTO(BaseModel):
    label: str
    confidence: float


class ClassificationDTO(AnalysisDTO):
    labels: list[LabelScoreDTO] = Field(description="Best first; one entry unless multi_label")


class PiiMatchDTO(BaseModel):
    type: PiiType
    text: str
    start: int
    end: int


class RedactionDTO(AnalysisDTO):
    redacted_text: str
    entities: list[PiiMatchDTO]


class EntityDTO(BaseModel):
    type: EntityType
    text: str


class EntitiesDTO(AnalysisDTO):
    entities: list[EntityDTO]


class KeywordsDTO(AnalysisDTO):
    keywords: list[str]


# --- Responses (results have no field rules, so NoMetadata) -------------------

SummaryResponse = ApiResponse[SummaryDTO, NoMetadata]
SentimentResponse = ApiResponse[SentimentDTO, NoMetadata]
ClassificationResponse = ApiResponse[ClassificationDTO, NoMetadata]
RedactionResponse = ApiResponse[RedactionDTO, NoMetadata]
EntitiesResponse = ApiResponse[EntitiesDTO, NoMetadata]
KeywordsResponse = ApiResponse[KeywordsDTO, NoMetadata]
