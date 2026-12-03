import json
from typing import Any, Optional

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from card_templates.enums import FrontArt
from core.language import DEFAULT_LANGUAGE, Language
from cards.enums import CardFont, CardStatus, MusicTrack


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
    front_art: Optional[FrontArt] = None
    effects: CardEffects
    front_media_id: Optional[str] = None
    inside_media_id: Optional[str] = None
    music: Optional[MusicTrack] = None
    music_volume: int = 60
    voice_media_id: Optional[str] = None
    language: Language = DEFAULT_LANGUAGE
    status: CardStatus
    created_date: UtcDateTime
    updated_date: UtcDateTime

    @field_validator("effects", mode="before")
    @classmethod
    def parse_effects(cls, value: Any) -> Any:
        return json.loads(value or "{}") if isinstance(value, str) else value
