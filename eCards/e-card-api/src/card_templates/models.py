import json
from typing import Any

from pydantic import BaseModel, field_validator
from wiltech_labs_rest import UtcDateTime

from card_templates.enums import Occasion, TemplateCategory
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

    @field_validator("config", mode="before")
    @classmethod
    def parse_config(cls, value: Any) -> Any:
        return json.loads(value) if isinstance(value, str) else value

    def price_minor(self, currency: Currency) -> int:
        return self.price_gbp_minor if currency is Currency.GBP else self.price_eur_minor
