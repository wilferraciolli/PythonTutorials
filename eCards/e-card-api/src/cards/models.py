import json
from typing import Any, Optional

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from cards.enums import CardFont, CardStatus


class CardEffects(BaseModel):
    snow: bool = True
    sparkles: bool = False


class CardModel(BaseModel):
    """A `cards` row; `effects` is parsed from its JSON text."""
    id: str
    owner_key: str
    template_id: str
    title: str
    front_text: str
    inside_message: str
    signature: str
    font: Optional[CardFont] = None
    effects: CardEffects
    front_media_id: Optional[str] = None
    inside_media_id: Optional[str] = None
    status: CardStatus
    created_date: UtcDateTime
    updated_date: UtcDateTime

    @field_validator("effects", mode="before")
    @classmethod
    def parse_effects(cls, value: Any) -> Any:
        return json.loads(value or "{}") if isinstance(value, str) else value
