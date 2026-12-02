from fastapi import APIRouter, Depends, HTTPException

from card_templates.card_template_router import get_card_template_service
from card_templates.card_template_service import CardTemplateService
from card_templates.schemas import (
    CardTemplateAdminListResponse,
    CardTemplateAdminResponse,
    CardTemplateUpdateRequest,
)
from media.media_router import get_media_service
from media.media_service import MediaService
from media.schemas import MediaListResponse, MediaResponse
from orders.dependencies import get_order_service
from orders.order_service import OrderService
from orders.schemas import OrderListResponse, OrderResponse
from users.owner import require_admin_owner

# Admins only: require_admin_owner guards every route here.
router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin_owner)])


@router.get("/templates")
async def get_all_templates(
    service: CardTemplateService = Depends(get_card_template_service),
) -> CardTemplateAdminListResponse:
    return service.build_admin_list_response(await service.get_all_for_admin())


@router.put("/templates/{template_id}")
async def update_template(
    template_id: str,
    request: CardTemplateUpdateRequest,
    service: CardTemplateService = Depends(get_card_template_service),
) -> CardTemplateAdminResponse:
    template = await service.update_template(template_id, request)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found")
    return service.build_admin_response(template)


@router.get("/orders")
async def get_recent_orders(
    service: OrderService = Depends(get_order_service),
) -> OrderListResponse:
    return service.build_list_response(await service.get_recent_for_admin())


@router.post("/orders/{order_id}/refund")
async def refund_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.refund(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return service.build_response(order)


@router.get("/media")
async def get_recent_uploads(
    service: MediaService = Depends(get_media_service),
) -> MediaListResponse:
    """Newest uploads from everyone, for moderation."""
    return service.build_list_response(await service.get_recent_for_admin())


@router.post("/media/{media_id}/remove")
async def remove_upload(
    media_id: str,
    service: MediaService = Depends(get_media_service),
) -> MediaResponse:
    """Take an upload down: it disappears from every card, sent ones included."""
    media = await service.remove(media_id)
    if media is None:
        raise HTTPException(status_code=404, detail="Media not found")
    return service.build_response(media)
