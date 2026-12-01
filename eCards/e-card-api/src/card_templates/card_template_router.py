from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from wiltech_labs_core import get_database

from card_templates.card_template_repository import CardTemplateRepository
from card_templates.card_template_service import CardTemplateService
from card_templates.enums import TemplateCategory
from card_templates.schemas import CardTemplateListResponse, CardTemplateResponse

# Public: anyone can browse the gallery, signed in or not.
router = APIRouter(prefix="/templates", tags=["templates"])


def get_card_template_service(request: Request) -> CardTemplateService:
    return CardTemplateService(CardTemplateRepository(get_database(request)))


@router.get("")
async def get_templates(
    category: Optional[TemplateCategory] = None,
    service: CardTemplateService = Depends(get_card_template_service),
) -> CardTemplateListResponse:
    return service.build_list_response(await service.get_templates(category))


@router.get("/{template_id}")
async def get_template(
    template_id: str,
    service: CardTemplateService = Depends(get_card_template_service),
) -> CardTemplateResponse:
    template = await service.get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found")
    return service.build_response(template)
