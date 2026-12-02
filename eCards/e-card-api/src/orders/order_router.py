import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from wiltech_labs_core import Turnstile, client_ip, get_config, get_turnstile

from orders.dependencies import get_order_service
from orders.order_service import OrderService
from orders.payments import StripeSignatureError, session_status, verify_stripe_event
from orders.schemas import OrderCreateRequest, OrderListResponse, OrderResponse
from users.owner import Owner, get_owner

logger = logging.getLogger(__name__)

router = APIRouter(tags=["orders"])


TURNSTILE_HEADER = "X-Turnstile-Token"


async def require_human_guest(
    request: Request,
    owner: Owner = Depends(get_owner),
    turnstile: Turnstile = Depends(get_turnstile),
) -> Owner:
    """
    A guest's checkout sends emails to strangers, so it must pass Cloudflare
    Turnstile (`X-Turnstile-Token`, action `checkout`). Signed-in users are
    already known, and with no TURNSTILE_SECRET_KEY set nothing is checked.
    """
    if owner.is_guest and turnstile.enabled:
        result = await turnstile.verify(request.headers.get(TURNSTILE_HEADER), client_ip(request), action="checkout")
        if not result.success:
            raise HTTPException(status_code=403, detail="Please confirm you're not a robot, then try again.")
    return owner


@router.post("/cards/{card_id}/checkout", status_code=201)
async def checkout(
    card_id: str,
    request: OrderCreateRequest,
    owner: Owner = Depends(require_human_guest),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    """
    Price the card for every recipient and start payment. With Stripe, send
    the buyer to the order's `links.pay`; in fake mode the order comes back
    already PAID.
    """
    return service.build_response(await service.checkout(owner.key, card_id, request))


@router.get("/orders")
async def get_orders(
    owner: Owner = Depends(get_owner),
    service: OrderService = Depends(get_order_service),
) -> OrderListResponse:
    return service.build_list_response(await service.get_orders(owner.key))


@router.get("/orders/{order_id}")
async def get_order(
    order_id: str,
    owner: Owner = Depends(get_owner),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.get_order(owner.key, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return service.build_response(order)


@router.post("/orders/{order_id}/confirm")
async def confirm_order(
    order_id: str,
    owner: Owner = Depends(get_owner),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.confirm(owner.key, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return service.build_response(order)


@router.post("/webhooks/stripe", include_in_schema=False)
async def stripe_webhook(
    request: Request,
    service: OrderService = Depends(get_order_service),
) -> dict:
    """Stripe calls this; trusted only through the signature, never through auth."""
    secret = get_config(request, "STRIPE_WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(status_code=404, detail="Not Found")

    payload = await request.body()
    try:
        event = verify_stripe_event(payload, request.headers.get("Stripe-Signature", ""), secret)
    except StripeSignatureError as error:
        logger.warning("rejected Stripe webhook: %s", error)
        raise HTTPException(status_code=400, detail="Invalid signature") from error

    session = (event.get("data") or {}).get("object") or {}
    order_id = (session.get("metadata") or {}).get("order_id") or session.get("client_reference_id")
    if not order_id:
        return {"received": True}

    event_type = event.get("type")
    if event_type in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        status = session_status(session)
        if status.paid:
            await service.complete_payment(order_id, status.payment_intent)
    elif event_type in ("checkout.session.expired", "checkout.session.async_payment_failed"):
        await service.expire(order_id)

    return {"received": True}
