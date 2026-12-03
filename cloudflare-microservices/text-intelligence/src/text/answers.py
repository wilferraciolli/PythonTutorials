"""
The JSON each prompt asks the LLM for. Every reply is validated against one of
these before the service trusts it: an LLM is an upstream API like any other.
Lenient where models vary (case of enum values, extra keys), strict on shape.
"""
from pydantic import BaseModel, ConfigDict, Field, field_validator

from text.enums import Sentiment


class LlmAnswer(BaseModel):
    model_config = ConfigDict(extra="ignore")


class SummaryAnswer(LlmAnswer):
    summary: str = ""
    bullets: list[str] = Field(default_factory=list)


class SentimentAnswer(LlmAnswer):
    label: Sentiment
    score: float = Field(ge=-1, le=1)

    @field_validator("label", mode="before")
    @classmethod
    def upper(cls, value):
        return value.upper() if isinstance(value, str) else value


class LabelScoreAnswer(LlmAnswer):
    label: str
    confidence: float = Field(ge=0, le=1)


class ClassificationAnswer(LlmAnswer):
    labels: list[LabelScoreAnswer]


class FoundText(LlmAnswer):
    type: str
    text: str


class FoundTextAnswer(LlmAnswer):
    """Entities and LLM-found PII: a list of {type, text}."""
    entities: list[FoundText] = Field(default_factory=list)


class KeywordsAnswer(LlmAnswer):
    keywords: list[str]
