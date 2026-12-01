from decimal import Decimal
from typing import Any, Optional

from pydantic import Field
from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    CamelModel,
    FieldMetadata,
    Money,
)

from card_templates.enums import Occasion, TemplateCategory


class TemplatePrices(CamelModel):
    """One price per supported currency."""
    gbp: Money
    eur: Money


class CardTemplateDTO(CamelLinkedResource):
    id: str
    slug: str
    name: str
    description: str
    occasion: Occasion
    category: TemplateCategory
    is_premium: bool
    prices: TemplatePrices
    config: dict[str, Any]


class CardTemplateAdminDTO(CardTemplateDTO):
    is_published: bool


class CardTemplateMetadata(CamelMetadataBase):
    id: FieldMetadata
    category: FieldMetadata
    occasion: FieldMetadata


class CardTemplateUpdateRequest(CamelModel):
    """Admin: `PUT /admin/templates/{id}`. Only the fields sent are changed."""
    is_published: Optional[bool] = None
    price_gbp: Optional[Decimal] = Field(default=None, ge=0, le=100)
    price_eur: Optional[Decimal] = Field(default=None, ge=0, le=100)


CardTemplateResponse = ApiResponse[CardTemplateDTO, CardTemplateMetadata]
CardTemplateListResponse = ApiResponse[list[CardTemplateDTO], CardTemplateMetadata]
CardTemplateAdminResponse = ApiResponse[CardTemplateAdminDTO, CardTemplateMetadata]
CardTemplateAdminListResponse = ApiResponse[list[CardTemplateAdminDTO], CardTemplateMetadata]
