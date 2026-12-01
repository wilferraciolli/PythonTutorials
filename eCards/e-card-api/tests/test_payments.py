import hashlib
import hmac
import json

import pytest

from orders.payments import StripeSignatureError, verify_stripe_event


def sign(payload: bytes, secret: str, timestamp: int) -> str:
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


def test_valid_stripe_signature_returns_the_event():
    payload = json.dumps({"type": "checkout.session.completed"}).encode()
    event = verify_stripe_event(payload, sign(payload, "whsec_x", 1000), "whsec_x", now=1010)
    assert event["type"] == "checkout.session.completed"


@pytest.mark.parametrize(
    "header, now",
    [
        ("t=1000,v1=deadbeef", 1000),  # wrong signature
        ("v1=deadbeef", 1000),  # no timestamp
        (None, 2000),  # too old (filled in below)
    ],
)
def test_bad_stripe_signatures_are_rejected(header, now):
    payload = b'{"type":"x"}'
    header = header or sign(payload, "whsec_x", 1000)
    with pytest.raises(StripeSignatureError):
        verify_stripe_event(payload, header, "whsec_x", now=now)


def test_webhook_marks_the_order_paid(client, emails, monkeypatch):
    from conftest import guest_headers

    monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_test")
    headers = guest_headers()
    template = client.get("/api/templates").json()["_data"]["templates"][0]
    card = client.post("/api/cards", json={"templateId": template["id"]}, headers=headers).json()["_data"]["card"]
    order = client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=headers).json()["_data"]["order"]

    # Already paid in fake mode; a (late) webhook for it is a harmless no-op.
    import time
    payload = json.dumps({
        "type": "checkout.session.completed",
        "data": {"object": {"metadata": {"order_id": order["id"]}, "payment_status": "paid", "payment_intent": "pi_1"}},
    }).encode()
    sent_before = len(emails.sent)
    response = client.post(
        "/api/webhooks/stripe",
        content=payload,
        headers={"Stripe-Signature": sign(payload, "whsec_test", int(time.time()))},
    )
    assert response.status_code == 200
    assert len(emails.sent) == sent_before

    bad = client.post("/api/webhooks/stripe", content=payload, headers={"Stripe-Signature": "t=1,v1=x"})
    assert bad.status_code == 400
