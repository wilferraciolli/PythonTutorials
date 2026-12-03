import json
from typing import Any

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from card_templates.enums import Occasion, TemplateCategory
from core.language import Language
from core.money import Currency


class CardTemplateModel(BaseModel):
    """A `card_templates` row; `config` is parsed from its JSON text."""
    id: str
    slug: str
    name: str
    description: str
    occasion: Occasion
    category: TemplateCategory
    config: dict[str, Any]
    price_gbp_minor: int
    price_eur_minor: int
    is_premium: bool
    is_published: bool
    sort_order: int
    created_date: UtcDateTime
    # {"pt-BR": {"name", "description", "defaultFrontText", "defaultMessage"}, "el-GR": {...}}
    translations: dict[str, dict[str, str]] = {}

    @field_validator("config", "translations", mode="before")
    @classmethod
    def parse_config(cls, value: Any) -> Any:
        return json.loads(value) if isinstance(value, str) else value

    def text(self, language: Language, field: str) -> str:
        """A translatable field (name, description, defaultFrontText, defaultMessage) in `language`, else English."""
        english = getattr(self, field) if field in ("name", "description") else str(self.config.get(field, ""))
        return self.translations.get(language.value, {}).get(field) or english

    def localized_config(self, language: Language) -> dict[str, Any]:
        """The design's config with its default greeting and message in `language`."""
        return {
            **self.config,
            "defaultFrontText": self.text(language, "defaultFrontText"),
            "defaultMessage": self.text(language, "defaultMessage"),
        }

    def price_minor(self, currency: Currency) -> int:
        return self.price_gbp_minor if currency is Currency.GBP else self.price_eur_minor
