"""Signed-in users, admins, Stripe, and the safety features (limits, blocks, revoke, moderation, privacy)."""
import json
import time
from urllib.parse import parse_qs

import httpx
import pytest
from wiltech_labs_auth import AuthenticatedUser

import users.owner as owner_module
from conftest import ANIMATED_GIF, guest_headers
from main import app
from orders.payments import StripePaymentGateway, get_payment_gateway
from test_payments import sign


@pytest.fixture
def clerk(monkeypatch):
    """Bearer tokens become users: `Bearer alice` is Alice; `Bearer admin-zoe` also has the ADMIN role."""
    async def fake_clerk(request, credentials):
        name = credentials.credentials
        return AuthenticatedUser(
            id=f"user_{name}",
            name=name.title(),
            email=f"{name}@example.com",
            role_ids=["ADMIN"] if name.startswith("admin") else ["STANDARD"],
            claims={},
        )
    monkeypatch.setattr(owner_module, "get_authenticated_user", fake_clerk)


def bearer(name: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {name}"}


def template_id(client) -> str:
    return client.get("/api/templates").json()["_data"]["templates"][0]["id"]


def new_card(client, headers) -> dict:
    return client.post("/api/cards", json={"templateId": template_id(client)}, headers=headers).json()["_data"]["card"]


def buy(client, headers, card, recipients, sender="sam@example.com", **extra):
    return client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": sender,
        "recipients": [{"name": name, "email": email} for name, email in recipients], **extra,
    }, headers=headers)


# --- signed-in users and admins ----------------------------------------------------------------

def test_signed_in_user_has_a_profile_and_their_own_cards(client, clerk):
    me = client.get("/api/me", headers=bearer("alice")).json()["_data"]["me"]
    assert me["name"] == "Alice"
    assert me["email"] == "alice@example.com"

    card = new_card(client, bearer("alice"))
    assert client.get(f"/api/cards/{card['id']}", headers=bearer("alice")).status_code == 200
    assert client.get(f"/api/cards/{card['id']}", headers=bearer("bob")).status_code == 404
    # A guest token sent alongside doesn't change who owns things: the account wins.
    both = {**bearer("alice"), **guest_headers()}
    assert [c["id"] for c in client.get("/api/cards", headers=both).json()["_data"]["cards"]] == [card["id"]]


def test_me_needs_sign_in(client):
    assert client.get("/api/me", headers=guest_headers()).status_code == 401


def test_signing_in_claims_the_guest_cards(client, clerk):
    guest = guest_headers()
    draft = new_card(client, guest)
    client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest)

    response = client.post("/api/me/claim-guest", headers={**bearer("alice"), **guest})
    assert response.status_code == 200
    assert "moved to your account" in response.json()["_messages"][0]["value"]

    assert [c["id"] for c in client.get("/api/cards", headers=bearer("alice")).json()["_data"]["cards"]] == [draft["id"]]
    assert len(client.get("/api/media", headers=bearer("alice")).json()["_data"]["mediaList"]) == 1
    assert client.get("/api/cards", headers=guest).json()["_data"]["cards"] == []


def test_admins_manage_templates_and_refund_orders(client, clerk, emails):
    assert client.get("/api/admin/orders", headers=bearer("alice")).status_code == 403

    admin = bearer("admin-zoe")
    templates = client.get("/api/admin/templates", headers=admin).json()["_data"]["templates"]
    tree = templates[0]
    updated = client.put(
        tree["links"]["updateTemplate"]["href"], json={"priceGbp": 3.0, "isPublished": False}, headers=admin
    ).json()["_data"]["template"]
    assert updated["prices"]["gbp"] == 3.0
    assert updated["isPublished"] is False
    assert len(client.get("/api/templates").json()["_data"]["templates"]) == 17

    client.put(tree["links"]["updateTemplate"]["href"], json={"isPublished": True}, headers=admin)
    guest = guest_headers()
    order = buy(client, guest, new_card(client, guest), [("Ana", "ana@example.com")]).json()["_data"]["order"]
    assert order["totalAmount"] == 3.0

    orders = client.get("/api/admin/orders", headers=admin).json()["_data"]["orders"]
    refunded = client.post(orders[0]["links"]["refund"]["href"], headers=admin).json()["_data"]["order"]
    assert refunded["status"] == "REFUNDED"
    assert client.post(orders[0]["links"]["refund"]["href"], headers=admin).status_code == 409


# --- Stripe ------------------------------------------------------------------------------------

def test_stripe_checkout_then_webhook(client, emails, monkeypatch):
    sessions: dict[str, dict] = {}

    def stripe(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer sk_test_x"
        if request.method == "POST" and request.url.path == "/v1/checkout/sessions":
            form = {key: values[0] for key, values in parse_qs(request.content.decode()).items()}
            assert form["line_items[0][price_data][currency]"] == "eur"
            assert form["line_items[0][price_data][unit_amount]"] == "299"
            assert form["line_items[0][quantity]"] == "2"
            session = {"id": "cs_1", "url": "https://checkout.stripe.test/cs_1", "status": "open",
                       "payment_status": "unpaid", "metadata": {"order_id": form["metadata[order_id]"]}}
            sessions["cs_1"] = session
            return httpx.Response(200, json=session)
        if request.method == "GET" and request.url.path == "/v1/checkout/sessions/cs_1":
            return httpx.Response(200, json=sessions["cs_1"])
        return httpx.Response(404, json={})

    gateway = StripePaymentGateway("sk_test_x", transport=httpx.MockTransport(stripe))
    app.dependency_overrides[get_payment_gateway] = lambda: gateway
    monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_test")

    guest = guest_headers()
    card = new_card(client, guest)
    response = client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "EUR", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com"}, {"name": "Ben", "email": "ben@example.com"}],
    }, headers=guest)
    order = response.json()["_data"]["order"]
    assert order["status"] == "PENDING"
    assert order["links"]["pay"]["href"] == "https://checkout.stripe.test/cs_1"
    assert emails.sent == []

    # Back from Stripe before paying: still pending.
    assert client.post(f"/api/orders/{order['id']}/confirm", headers=guest).json()["_data"]["order"]["status"] == "PENDING"

    sessions["cs_1"].update(payment_status="paid", status="complete", payment_intent="pi_1")
    payload = json.dumps({"type": "checkout.session.completed", "data": {"object": sessions["cs_1"]}}).encode()
    hook = client.post("/api/webhooks/stripe", content=payload,
                       headers={"Stripe-Signature": sign(payload, "whsec_test", int(time.time()))})
    assert hook.status_code == 200

    paid = client.get(f"/api/orders/{order['id']}", headers=guest).json()["_data"]["order"]
    assert paid["status"] == "PAID"
    assert {r["status"] for r in paid["recipients"]} == {"SENT"}
    assert len(emails.sent) == 3  # receipt + two cards

    # A repeated webhook does nothing more.
    client.post("/api/webhooks/stripe", content=payload,
                headers={"Stripe-Signature": sign(payload, "whsec_test", int(time.time()))})
    assert len(emails.sent) == 3


# --- safety --------------------------------------------------------------------------------------

def test_recipients_can_block_a_sender(client, emails):
    guest = guest_headers()
    order = buy(client, guest, new_card(client, guest), [("Ana", "ana@example.com")]).json()["_data"]["order"]
    card_email = next(m for m in emails.sent if m.to == ("ana@example.com",))
    assert "Don't want cards from Sam?" in card_email.html
    token = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]["viewPath"].removeprefix("/c/")

    blocked = client.post(f"/api/c/{token}/block", json={"scope": "SENDER"})
    assert blocked.status_code == 200
    assert "won't get any more cards from Sam" in blocked.json()["_messages"][0]["value"]

    assert order["status"] == "PAID"

    # Sam can't send to Ana again, but someone else still can.
    again = buy(client, guest, new_card(client, guest), [("Ana", "ana@example.com")])
    assert again.status_code in (400, 422)
    assert "asked not to receive cards" in again.text
    kim = guest_headers()
    assert buy(client, kim, new_card(client, kim), [("Ana", "ana@example.com")], sender="kim@example.com").status_code == 201


def test_blocking_everyone_stops_scheduled_cards(client, emails):
    from datetime import datetime, timedelta, timezone

    guest = guest_headers()
    first = buy(client, guest, new_card(client, guest), [("Ana", "ana@example.com")])
    token = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]["viewPath"][3:]
    later = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    other = guest_headers()
    buy(client, other, new_card(client, other), [("Ana", "ana@example.com")], sender="kim@example.com", sendAt=later)

    client.post(f"/api/c/{token}/block", json={"scope": "ALL"})
    scheduled = client.get("/api/deliveries", headers=other).json()["_data"]["deliveries"][0]
    assert scheduled["status"] == "BLOCKED"
    assert first.status_code == 201


def test_senders_can_revoke_a_sent_link(client):
    guest = guest_headers()
    buy(client, guest, new_card(client, guest), [("Ana", "ana@example.com")])
    delivery = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]
    token = delivery["viewPath"][3:]
    assert client.get(f"/api/c/{token}").status_code == 200

    revoked = client.post(delivery["links"]["revokeDelivery"]["href"], headers=guest).json()
    assert revoked["_data"]["delivery"]["status"] == "REVOKED"
    assert client.get(f"/api/c/{token}").status_code == 404
    # The unsubscribe link in the email still works after revoking.
    assert client.post(f"/api/c/{token}/block", json={"scope": "SENDER"}).status_code == 200


def test_daily_limits(client, monkeypatch):
    import cards.card_service as card_service
    import media.media_service as media_service

    monkeypatch.setattr(card_service, "MAX_CARDS_PER_DAY", 2)
    monkeypatch.setattr(media_service, "MAX_UPLOADS_PER_DAY", 1)
    guest = guest_headers()
    new_card(client, guest)
    new_card(client, guest)
    assert client.post("/api/cards", json={"templateId": template_id(client)}, headers=guest).status_code == 429

    upload = lambda: client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest)
    assert upload().status_code == 201
    assert upload().status_code == 429


def test_admin_can_take_down_an_upload(client, clerk):
    guest = guest_headers()
    media = client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest).json()["_data"]["media"]
    card = new_card(client, guest)
    client.put(f"/api/cards/{card['id']}", json={"frontMediaId": media["id"]}, headers=guest)

    admin = bearer("admin-zoe")
    uploads = client.get("/api/admin/media", headers=admin).json()["_data"]["mediaList"]
    assert uploads[0]["id"] == media["id"]
    removed = client.post(uploads[0]["links"]["removeMedia"]["href"], headers=admin).json()["_data"]["media"]
    assert removed["status"] == "REMOVED"

    assert client.get(media["links"]["content"]["href"]).status_code == 404
    assert client.get(f"/api/cards/{card['id']}", headers=guest).json()["_data"]["card"]["frontMedia"] is None
    assert client.get("/api/media", headers=guest).json()["_data"]["mediaList"] == []
    assert client.put(f"/api/cards/{card['id']}", json={"frontMediaId": media["id"]}, headers=guest).status_code in (400, 422)


def test_choosing_other_artwork(client):
    guest = guest_headers()
    card = new_card(client, guest)
    assert card["frontArt"] == "tree"
    assert card["customFrontArt"] is False

    snowman = client.put(f"/api/cards/{card['id']}", json={"frontArt": "snowman"}, headers=guest).json()["_data"]["card"]
    assert (snowman["frontArt"], snowman["customFrontArt"]) == ("snowman", True)
    reset = client.put(f"/api/cards/{card['id']}", json={"frontArt": None}, headers=guest).json()["_data"]["card"]
    assert (reset["frontArt"], reset["customFrontArt"]) == ("tree", False)
    assert client.put(f"/api/cards/{card['id']}", json={"frontArt": "dragon"}, headers=guest).status_code == 422


def test_export_and_erase_my_data(client):
    guest = guest_headers()
    bought = new_card(client, guest)
    buy(client, guest, bought, [("Ana", "ana@example.com")])
    new_card(client, guest)  # a draft
    client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest)

    data = client.get("/api/my-data", headers=guest).json()["_data"]["myData"]
    assert data["owner"] == "guest"
    assert (len(data["cards"]), len(data["uploads"]), len(data["orders"]), len(data["sentCards"])) == (2, 1, 1, 1)

    erased = client.post("/api/my-data/erase", headers=guest).json()["_data"]["erased"]
    assert erased == {"draftsDeleted": 1, "uploadsDeleted": 1}
    after = client.get("/api/my-data", headers=guest).json()["_data"]["myData"]
    assert [c["id"] for c in after["cards"]] == [bought["id"]]
    assert len(after["orders"]) == 1


def test_outbox_writes_emails_to_files(tmp_path):
    import asyncio

    from wiltech_labs_core import EmailMessage

    from core.emails import OutboxEmailSender

    asyncio.run(OutboxEmailSender(str(tmp_path)).send(EmailMessage(
        to=("ana@example.com",), subject="Sam sent you a card", html="<p>Hi</p>", text="Hi",
    )))
    [written] = list(tmp_path.glob("*.html"))
    assert "ana@example.com" in written.read_text(encoding="utf-8")
