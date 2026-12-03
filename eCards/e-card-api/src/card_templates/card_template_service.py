from decimal import Decimal
from typing import Optional

from wiltech_labs_rest import API_PREFIX, Link, choice_field, read_only

from card_templates.card_template_repository import CardTemplateRepository
from card_templates.constants import (
    LINK_CREATE_CARD,
    LINK_SELF,
    LINK_UPDATE_TEMPLATE,
    TEMPLATE_DATA_NAME,
    TEMPLATES_DATA_NAME,
)
from card_templates.enums import Occasion, TemplateCategory
from card_templates.models import CardTemplateModel
from card_templates.schemas import (
    CardTemplateAdminDTO,
    CardTemplateAdminListResponse,
    CardTemplateAdminResponse,
    CardTemplateDTO,
    CardTemplateListResponse,
    CardTemplateMetadata,
    CardTemplateResponse,
    CardTemplateUpdateRequest,
    TemplatePrices,
)
from core.language import DEFAULT_LANGUAGE, Language
from core.money import from_minor


class CardTemplateService:
    """The public gallery of card designs, plus the admin's publish/price controls."""

    def __init__(self, repository: CardTemplateRepository) -> None:
        self.repository = repository

    async def get_templates(
        self,
        category: Optional[TemplateCategory],
        occasion: Optional[Occasion] = None,
        language: Language = DEFAULT_LANGUAGE,
    ) -> list[CardTemplateDTO]:
        return [self.to_dto(model, language) for model in await self.repository.get_all(category, occasion)]

    async def get_template(self, template_id: str, language: Language = DEFAULT_LANGUAGE) -> Optional[CardTemplateDTO]:
        model = await self.repository.get_by_id(template_id)
        return self.to_dto(model, language) if model and model.is_published else None

    async def get_all_for_admin(self) -> list[CardTemplateAdminDTO]:
        return [self.to_admin_dto(model) for model in await self.repository.get_all(include_unpublished=True)]

    async def update_template(self, template_id: str, request: CardTemplateUpdateRequest) -> Optional[CardTemplateAdminDTO]:
        if await self.repository.get_by_id(template_id) is None:
            return None
        updated = await self.repository.update(
            template_id,
            is_published=request.is_published,
            price_gbp_minor=self._to_minor(request.price_gbp),
            price_eur_minor=self._to_minor(request.price_eur),
        )
        return self.to_admin_dto(updated) if updated else None

    @staticmethod
    def _to_minor(amount: Optional[Decimal]) -> Optional[int]:
        return None if amount is None else int((amount * 100).to_integral_value())

    @staticmethod
    def build_links(model: CardTemplateModel) -> dict[str, Link]:
        return {
            LINK_SELF: Link(href=f"{API_PREFIX}/templates/{model.id}", method="GET"),
            LINK_CREATE_CARD: Link(href=f"{API_PREFIX}/cards", method="POST"),
        }

    def to_dto(self, model: CardTemplateModel, language: Language = DEFAULT_LANGUAGE) -> CardTemplateDTO:
        return CardTemplateDTO(
            id=model.id,
            slug=model.slug,
            name=model.text(language, "name"),
            description=model.text(language, "description"),
            occasion=model.occasion,
            category=model.category,
            is_premium=model.is_premium,
            prices=TemplatePrices(gbp=from_minor(model.price_gbp_minor), eur=from_minor(model.price_eur_minor)),
            config=model.localized_config(language),
            links=self.build_links(model),
        )

    def to_admin_dto(self, model: CardTemplateModel) -> CardTemplateAdminDTO:
        dto = self.to_dto(model)
        links = dict(dto.links)
        links[LINK_UPDATE_TEMPLATE] = Link(href=f"{API_PREFIX}/admin/templates/{model.id}", method="PUT")
        return CardTemplateAdminDTO(**dto.model_dump(by_alias=False, exclude={"links"}), links=links, is_published=model.is_published)

    @staticmethod
    def build_metadata() -> CardTemplateMetadata:
        return CardTemplateMetadata(
            id=read_only(hidden=True),
            category=choice_field(TemplateCategory),
            occasion=choice_field(Occasion),
        )

    def build_response(self, template: CardTemplateDTO) -> CardTemplateResponse:
        return CardTemplateResponse.of(TEMPLATE_DATA_NAME, template, self.build_metadata())

    def build_list_response(self, templates: list[CardTemplateDTO]) -> CardTemplateListResponse:
        return CardTemplateListResponse.of(TEMPLATES_DATA_NAME, templates, self.build_metadata())

    def build_admin_response(self, template: CardTemplateAdminDTO) -> CardTemplateAdminResponse:
        return CardTemplateAdminResponse.of(TEMPLATE_DATA_NAME, template, self.build_metadata())

    def build_admin_list_response(self, templates: list[CardTemplateAdminDTO]) -> CardTemplateAdminListResponse:
        return CardTemplateAdminListResponse.of(TEMPLATES_DATA_NAME, templates, self.build_metadata())
