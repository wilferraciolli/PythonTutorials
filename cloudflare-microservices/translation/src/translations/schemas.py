from enum import Enum
from typing import Any, Optional, Union

from pydantic import BaseModel, Field, field_validator
from wiltech_labs_rest import ApiResponse, NoMetadata

LANGUAGE = r"^[a-z]{2,3}(-[A-Z]{2})?$"
MAX_STRINGS = 200
MAX_TOTAL_CHARS = 20_000


class EngineName(str, Enum):
    LLM = "LLM"        # Groq, then Workers AI chat: natural, keeps tone and placeholders
    M2M100 = "M2M100"  # Workers AI m2m100: literal, cheap, needs `source`


class _Common(BaseModel):
    source: str = Field("auto", pattern=r"^(auto|[a-z]{2,3}(-[A-Z]{2})?)$", description="ISO 639-1, or auto")
    target: str = Field(pattern=LANGUAGE, description="ISO 639-1, e.g. pt or pt-BR")
    engine: EngineName = EngineName.LLM
    glossary: dict[str, str] = Field(default_factory=dict, max_length=50,
                                     description="Terms that must be translated a fixed way, or kept: {\"Workers\": \"Workers\"}")


class TranslationRequest(_Common):
    text: Union[str, list[str]] = Field(description="One string or a list of strings")

    @field_validator("text")
    @classmethod
    def within_limits(cls, value):
        texts = [value] if isinstance(value, str) else value
        if not texts or len(texts) > MAX_STRINGS:
            raise ValueError(f"send 1 to {MAX_STRINGS} strings")
        if sum(len(t) for t in texts) > MAX_TOTAL_CHARS:
            raise ValueError(f"the strings add up to more than {MAX_TOTAL_CHARS} characters")
        return value


class I18nRequest(_Common):
    messages: dict[str, Any] = Field(description="An i18n file: nested objects of strings, e.g. ngx-translate/i18next JSON")


class TranslatedItemDTO(BaseModel):
    text: str
    translated: str
    placeholders_ok: bool
    cached: bool


class TranslationDTO(BaseModel):
    source: Optional[str] = Field(None, description="The language given, or the one detected")
    target: str
    engine: EngineName
    provider: Optional[str] = None
    model: Optional[str] = None
    items: list[TranslatedItemDTO]


class I18nDTO(BaseModel):
    source: Optional[str] = None
    target: str
    engine: EngineName
    messages: dict[str, Any] = Field(description="Same structure, values translated")
    strings: int
    cached: int
    broken_placeholders: list[str] = Field(description="Keys whose placeholders didn't survive; review them")


TranslationResponse = ApiResponse[TranslationDTO, NoMetadata]
I18nResponse = ApiResponse[I18nDTO, NoMetadata]
