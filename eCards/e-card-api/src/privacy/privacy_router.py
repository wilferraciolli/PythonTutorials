"""
Privacy (GDPR): download everything we keep about you, and delete what can
be deleted. Works for guests and signed-in users alike.

Erasing removes drafts and uploads that no bought card uses. Bought cards,
orders and deliveries are kept: recipients may still open their cards, and
orders are accounting records.
"""
from fastapi import APIRouter, Depends, Request
from wiltech_labs_core import get_database, get_file_store
from wiltech_labs_rest import Message, MessageType, NoMetadata, utc_now

from cards.card_repository import CardRepository
from cards.card_router import get_card_service
from cards.card_service import CardService
from deliveries.delivery_router import get_delivery_service
from deliveries.delivery_service import DeliveryService
from media.media_repository import MediaRepository
from media.media_router import get_media_service
from media.media_service import MediaService
from orders.dependencies import get_order_service
from orders.order_service import OrderService
from privacy.privacy_service import PrivacyService
from privacy.schemas import ErasedResponse, MyDataDTO, MyDataResponse
from users.owner import Owner, get_owner

router = APIRouter(prefix="/my-data", tags=["privacy"])

MY_DATA_NAME = "myData"
ERASED_DATA_NAME = "erased"


def get_privacy_service(request: Request) -> PrivacyService:
    db = get_database(request)
    return PrivacyService(CardRepository(db), MediaRepository(db), get_file_store(request))


@router.get("")
async def export_my_data(
    owner: Owner = Depends(get_owner),
    cards: CardService = Depends(get_card_service),
    media: MediaService = Depends(get_media_service),
    orders: OrderService = Depends(get_order_service),
    deliveries: DeliveryService = Depends(get_delivery_service),
) -> MyDataResponse:
    data = MyDataDTO(
        exported_date=utc_now(),
        owner="guest" if owner.is_guest else "user",
        cards=await cards.get_cards(owner.key),
        uploads=await media.get_mine(owner.key),
        orders=await orders.get_orders(owner.key),
        sent_cards=await deliveries.get_deliveries(owner.key),
    )
    return MyDataResponse.of(MY_DATA_NAME, data, NoMetadata())


@router.post("/erase")
async def erase_my_data(
    owner: Owner = Depends(get_owner),
    service: PrivacyService = Depends(get_privacy_service),
) -> ErasedResponse:
    erased = await service.erase(owner.key)
    return ErasedResponse.of(
        ERASED_DATA_NAME,
        erased,
        NoMetadata(),
        messages=[Message(
            type=MessageType.SUCCESS,
            value=(
                f"Deleted {erased.drafts_deleted} draft(s) and {erased.uploads_deleted} upload(s)."
                " Bought cards and orders are kept."
            ),
        )],
    )
