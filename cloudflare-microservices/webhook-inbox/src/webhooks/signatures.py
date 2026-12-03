"""
Webhook signature checks. Each takes the raw body bytes exactly as received:
re-serialised JSON would never match.
"""
import hashlib
import hmac
import time
from typing import Mapping, Optional

from wiltech_labs_auth import WebhookVerificationError, verify_svix_signature

from webhooks.enums import Verification

STRIPE_TOLERANCE_SECONDS = 5 * 60
DEFAULT_HMAC_HEADER = "x-signature"


def _hex_hmac(secret: str, body: bytes) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def verify(kind: Verification, secret: Optional[str], header: Optional[str], headers: Mapping[str, str],
           body: bytes, now: Optional[float] = None) -> Optional[bool]:
    """True/False for a checked signature, None when the inbox doesn't verify."""
    if kind == Verification.NONE or not secret:
        return None
    now = time.time() if now is None else now

    if kind == Verification.HMAC_SHA256:
        # Generic: hex HMAC-SHA256 of the body, optionally prefixed "sha256=".
        sent = (headers.get((header or DEFAULT_HMAC_HEADER).lower()) or "").removeprefix("sha256=").strip()
        return bool(sent) and hmac.compare_digest(sent.lower(), _hex_hmac(secret, body))

    if kind == Verification.GITHUB:
        sent = headers.get("x-hub-signature-256") or ""
        return sent.startswith("sha256=") and hmac.compare_digest(sent[7:], _hex_hmac(secret, body))

    if kind == Verification.STRIPE:
        # Stripe-Signature: t=1700000000,v1=<hex>[,v1=<hex>...] over "{t}.{body}".
        parts = [item.split("=", 1) for item in (headers.get("stripe-signature") or "").split(",") if "=" in item]
        timestamp = next((value for name, value in parts if name == "t"), None)
        if not timestamp or not timestamp.isdigit() or abs(now - int(timestamp)) > STRIPE_TOLERANCE_SECONDS:
            return False
        expected = _hex_hmac(secret, f"{timestamp}.".encode() + body)
        return any(name == "v1" and hmac.compare_digest(value, expected) for name, value in parts)

    if kind == Verification.SVIX:
        try:
            verify_svix_signature(secret, headers, body, now=now)
            return True
        except (WebhookVerificationError, ValueError):
            return False

    return False
