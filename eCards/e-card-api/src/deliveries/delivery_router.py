from fastapi import APIRouter, Depends, HTTPException, Request
from wiltech_labs_core import get_database

from cards.card_repository import CardRepository
from deliveries.delivery_repository import DeliveryRepository
from deliveries.delivery_service import DeliveryService
from deliveries.schemas import DeliveryListResponse, DeliveryResponse
from orders.order_repository import OrderRepository
from users.owner import Owner, get_owner

router = APIRouter(prefix="/deliveries", tags=["deliveries"])


def get_delivery_service(request: Request) -> DeliveryService:
    db = get_database(request)
    return DeliveryService(DeliveryRepository(db), OrderRepository(db), CardRepository(db))


@router.get("")
async def get_deliveries(
    owner: Owner = Depends(get_owner),
    service: DeliveryService = Depends(get_delivery_service),
) -> DeliveryListResponse:
    return service.build_list_response(await service.get_deliveries(owner.key))


@router.post("/{delivery_id}/cancel")
async def cancel_delivery(
    delivery_id: str,
    owner: Owner = Depends(get_owner),
    service: DeliveryService = Depends(get_delivery_service),
) -> DeliveryResponse:
    delivery = await service.cancel(owner.key, delivery_id)
    if delivery is None:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return service.build_response(delivery)


@router.post("/{delivery_id}/revoke")
async def revoke_delivery(
    delivery_id: str,
    owner: Owner = Depends(get_owner),
    service: DeliveryService = Depends(get_delivery_service),
) -> DeliveryResponse:
    delivery = await service.revoke(owner.key, delivery_id)
    if delivery is None:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return service.build_response(delivery)
