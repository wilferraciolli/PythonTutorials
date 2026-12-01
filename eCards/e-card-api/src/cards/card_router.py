from fastapi import APIRouter, Depends, HTTPException, Request, Response
from wiltech_labs_core import get_database

from card_templates.card_template_repository import CardTemplateRepository
from cards.card_repository import CardRepository
from cards.card_service import CardService
from cards.schemas import (
    CardCreateRequest,
    CardListResponse,
    CardResponse,
    CardUpdateRequest,
)
from media.media_repository import MediaRepository
from users.owner import Owner, get_owner

# Every route needs an owner: a signed-in user or a guest (X-Guest-Token).
router = APIRouter(prefix="/cards", tags=["cards"])


def get_card_service(request: Request) -> CardService:
    db = get_database(request)
    return CardService(CardRepository(db), CardTemplateRepository(db), MediaRepository(db))


@router.get("")
async def get_cards(
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> CardListResponse:
    return service.build_list_response(await service.get_cards(owner.key))


@router.post("", status_code=201)
async def create_card(
    request: CardCreateRequest,
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> CardResponse:
    return service.build_response(await service.create_card(owner.key, request))


@router.get("/{card_id}")
async def get_card(
    card_id: str,
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> CardResponse:
    card = await service.get_card(owner.key, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return service.build_response(card)


@router.put("/{card_id}")
async def update_card(
    card_id: str,
    request: CardUpdateRequest,
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> CardResponse:
    card = await service.update_card(owner.key, card_id, request)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return service.build_response(card)


@router.post("/{card_id}/duplicate", status_code=201)
async def duplicate_card(
    card_id: str,
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> CardResponse:
    card = await service.duplicate_card(owner.key, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return service.build_response(card)


@router.delete("/{card_id}", status_code=204)
async def delete_card(
    card_id: str,
    owner: Owner = Depends(get_owner),
    service: CardService = Depends(get_card_service),
) -> Response:
    if not await service.delete_card(owner.key, card_id):
        raise HTTPException(status_code=404, detail="Card not found")
    return Response(status_code=204)
