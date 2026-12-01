"""
Taking payment, chosen per runtime like the Database and the EmailSender.

PAYMENT_MODE:
- fake (default): no money moves; an order is paid the moment it is checked
  out. For local development and tests.
- stripe: Stripe Checkout, through Stripe's HTTP API with httpx (no SDK, so
  it also runs in a Cloudflare Python Worker). Needs STRIPE_SECRET_KEY and,
  for the webhook, STRIPE_WEBHOOK_SECRET.
"""
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Any, Optional, Protocol

import httpx
from starlette.requests import HTTPConnection
from wiltech_labs_core import UpstreamError, get_config

from core.money import Currency

STRIPE_API_URL = "https://api.stripe.com/v1"
STRIPE_SIGNATURE_TOLERANCE_SECONDS = 300


@dataclass(frozen=True)
class CheckoutRequest:
    order_id: str
    description: str
    currency: Currency
    unit_amount_minor: int
    quantity: int
    customer_email: str
    success_url: str
    cancel_url: str


@dataclass(frozen=True)
class CheckoutSession:
    ref: str
    url: str


@dataclass(frozen=True)
class PaymentStatus:
    paid: bool
    payment_intent: Optional[str] = None
    expired: bool = False


class PaymentGateway(Protocol):
    provider: str
    # True when checkout needs no redirect: the order is paid straight away.
    pays_immediately: bool

    async def create_checkout(self, request: CheckoutRequest) -> CheckoutSession: ...

    async def get_status(self, ref: str) -> PaymentStatus: ...

    async def refund(self, payment_intent: str) -> None: ...


class FakePaymentGateway:
    provider = "fake"
    pays_immediately = True

    async def create_checkout(self, request: CheckoutRequest) -> CheckoutSession:
        return CheckoutSession(ref=f"fake_cs_{request.order_id}", url=request.success_url)

    async def get_status(self, ref: str) -> PaymentStatus:
        return PaymentStatus(paid=True, payment_intent=f"fake_pi_{ref}")

    async def refund(self, payment_intent: str) -> None:
        return None


class StripePaymentGateway:
    provider = "stripe"
    pays_immediately = False

    def __init__(self, secret_key: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._secret_key = secret_key
        self._transport = transport

    async def _call(self, method: str, path: str, data: Optional[dict[str, Any]] = None,
                    idempotency_key: Optional[str] = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self._secret_key}"}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        try:
            async with httpx.AsyncClient(timeout=15, transport=self._transport) as client:
                response = await client.request(method, f"{STRIPE_API_URL}{path}", data=data, headers=headers)
        except httpx.HTTPError as error:
            raise UpstreamError(f"Stripe could not be reached: {error}") from error
        if response.status_code >= 300:
            raise UpstreamError(f"Stripe refused the request ({response.status_code}): {response.text[:300]}")
        return response.json()

    async def create_checkout(self, request: CheckoutRequest) -> CheckoutSession:
        session = await self._call("POST", "/checkout/sessions", {
            "mode": "payment",
            "success_url": request.success_url,
            "cancel_url": request.cancel_url,
            "customer_email": request.customer_email,
            "client_reference_id": request.order_id,
            "metadata[order_id]": request.order_id,
            "payment_intent_data[metadata][order_id]": request.order_id,
            "line_items[0][quantity]": str(request.quantity),
            "line_items[0][price_data][currency]": request.currency.value.lower(),
            "line_items[0][price_data][unit_amount]": str(request.unit_amount_minor),
            "line_items[0][price_data][product_data][name]": request.description,
        }, idempotency_key=f"checkout-{request.order_id}")
        return CheckoutSession(ref=session["id"], url=session["url"])

    async def get_status(self, ref: str) -> PaymentStatus:
        session = await self._call("GET", f"/checkout/sessions/{ref}")
        return session_status(session)

    async def refund(self, payment_intent: str) -> None:
        await self._call("POST", "/refunds", {"payment_intent": payment_intent},
                         idempotency_key=f"refund-{payment_intent}")


def session_status(session: dict[str, Any]) -> PaymentStatus:
    return PaymentStatus(
        paid=session.get("payment_status") in ("paid", "no_payment_required"),
        payment_intent=session.get("payment_intent"),
        expired=session.get("status") == "expired",
    )


def get_payment_gateway(connection: HTTPConnection) -> PaymentGateway:
    mode = get_config(connection, "PAYMENT_MODE", "fake") or "fake"
    if mode == "fake":
        return FakePaymentGateway()
    if mode == "stripe":
        secret = get_config(connection, "STRIPE_SECRET_KEY")
        if not secret:
            raise RuntimeError("PAYMENT_MODE='stripe' needs STRIPE_SECRET_KEY")
        return StripePaymentGateway(secret)
    raise RuntimeError(f"unknown PAYMENT_MODE: {mode!r}")


class StripeSignatureError(ValueError):
    pass


def verify_stripe_event(payload: bytes, signature_header: str, secret: str,
                        now: Optional[float] = None) -> dict[str, Any]:
    """
    Check a webhook's `Stripe-Signature` (t=<unix>,v1=<hex hmac>) and return
    the event. https://docs.stripe.com/webhooks#verify-manually
    """
    parts: dict[str, list[str]] = {}
    for item in (signature_header or "").split(","):
        key, _, value = item.strip().partition("=")
        parts.setdefault(key, []).append(value)

    try:
        timestamp = int(parts["t"][0])
    except (KeyError, ValueError, IndexError) as error:
        raise StripeSignatureError("missing timestamp") from error

    if abs((now if now is not None else time.time()) - timestamp) > STRIPE_SIGNATURE_TOLERANCE_SECONDS:
        raise StripeSignatureError("timestamp outside tolerance")

    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, candidate) for candidate in parts.get("v1", [])):
        raise StripeSignatureError("signature mismatch")

    return json.loads(payload)
