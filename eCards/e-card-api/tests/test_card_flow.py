from datetime import datetime, timedelta, timezone

from conftest import ANIMATED_GIF, guest_headers


def first_template(client) -> dict:
    templates = client.get("/api/templates").json()["_data"]["templates"]
    return templates[0]


def create_card(client, headers) -> dict:
    template = first_template(client)
    response = client.post("/api/cards", json={"templateId": template["id"]}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["_data"]["card"]


def test_gallery_is_public_and_priced_in_both_currencies(client):
    response = client.get("/api/templates")
    assert response.status_code == 200
    templates = response.json()["_data"]["templates"]
    assert len(templates) == 18  # 12 Christmas + 6 New Year (4 + 2 of each in Banter)
    tree = next(t for t in templates if t["slug"] == "o-christmas-tree")
    assert tree["prices"] == {"gbp": 2.49, "eur": 2.99}
    assert tree["config"]["frontArt"] == "tree"
    assert response.json()["_messages"] == []

    elegant = client.get("/api/templates", params={"category": "ELEGANT"}).json()["_data"]["templates"]
    assert {t["category"] for t in elegant} == {"ELEGANT"}


def test_cards_need_a_guest_token_or_sign_in(client):
    assert client.get("/api/cards").status_code == 401
    assert client.get("/api/cards", headers={"X-Guest-Token": "too-short"}).status_code == 400


def test_a_new_card_starts_from_the_template_defaults(client):
    card = create_card(client, guest_headers())
    assert card["status"] == "DRAFT"
    assert card["frontText"] == "Merry Christmas"
    assert card["insideMessage"].startswith("Wishing you")
    assert card["font"] == "classic"
    assert card["effects"] == {"snow": True, "sparkles": False}
    assert {"updateCard", "deleteCard", "checkout", "duplicateCard"} <= card["links"].keys()


def test_guests_only_see_their_own_cards(client):
    card = create_card(client, guest_headers())
    other = guest_headers()
    assert client.get(f"/api/cards/{card['id']}", headers=other).status_code == 404
    assert client.get("/api/cards", headers=other).json()["_data"]["cards"] == []


def test_upload_and_put_an_animated_gif_on_the_card(client):
    headers = guest_headers()
    card = create_card(client, headers)

    upload = client.post("/api/media", files={"file": ("snow.gif", ANIMATED_GIF, "image/gif")}, headers=headers)
    assert upload.status_code == 201, upload.text
    media = upload.json()["_data"]["media"]
    assert media["contentType"] == "image/gif"
    assert media["kind"] == "ANIMATION"

    content = client.get(media["links"]["content"]["href"])
    assert content.status_code == 200
    assert content.content == ANIMATED_GIF

    updated = client.put(
        f"/api/cards/{card['id']}",
        json={"frontMediaId": media["id"], "insideMessage": "Love from us all", "signature": "The Smiths"},
        headers=headers,
    ).json()["_data"]["card"]
    assert updated["frontMedia"]["id"] == media["id"]
    assert updated["insideMessage"] == "Love from us all"

    cleared = client.put(f"/api/cards/{card['id']}", json={"frontMediaId": None}, headers=headers)
    assert cleared.json()["_data"]["card"]["frontMedia"] is None


def test_uploads_are_checked_by_content_not_name(client):
    response = client.post(
        "/api/media",
        files={"file": ("evil.gif", b"<script>alert(1)</script>", "image/gif")},
        headers=guest_headers(),
    )
    assert response.status_code in (400, 422)


def test_someone_elses_upload_cannot_be_used(client):
    owner, other = guest_headers(), guest_headers()
    media = client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=owner)
    card = create_card(client, other)
    response = client.put(
        f"/api/cards/{card['id']}", json={"frontMediaId": media.json()["_data"]["media"]["id"]}, headers=other
    )
    assert response.status_code in (400, 422)


def test_guest_buys_and_sends_a_card_now(client, emails):
    headers = guest_headers()
    card = create_card(client, headers)

    response = client.post(
        f"/api/cards/{card['id']}/checkout",
        json={
            "currency": "GBP",
            "senderName": "Sam",
            "senderEmail": "Sam@Example.com",
            "recipients": [
                {"name": "Ana", "email": "ana@example.com", "personalMessage": "See you on the 25th!"},
                {"name": "Ben", "email": "ben@example.com"},
            ],
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    order = response.json()["_data"]["order"]
    assert order["status"] == "PAID"
    assert order["currency"] == "GBP"
    assert order["unitAmount"] == 2.49
    assert order["totalAmount"] == 4.98
    assert order["senderEmail"] == "sam@example.com"
    assert {r["status"] for r in order["recipients"]} == {"SENT"}

    subjects = sorted(message.subject for message in emails.sent)
    assert subjects == [
        "Sam sent you a Christmas card 🎄",
        "Sam sent you a Christmas card 🎄",
        "Your eCards order: O Christmas Tree",
    ]
    ana_email = next(m for m in emails.sent if m.to == ("ana@example.com",))
    assert "See you on the 25th!" in ana_email.html
    assert ana_email.reply_to == "sam@example.com"

    # The bought card is locked.
    locked = client.put(f"/api/cards/{card['id']}", json={"frontText": "Changed"}, headers=headers)
    assert locked.status_code == 409
    assert client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Cy", "email": "cy@example.com"}],
    }, headers=headers).status_code == 409

    # Dashboard
    deliveries = client.get("/api/deliveries", headers=headers).json()["_data"]["deliveries"]
    assert len(deliveries) == 2
    ana = next(d for d in deliveries if d["recipientName"] == "Ana")
    assert ana["openedAt"] is None
    token = ana["viewPath"].removeprefix("/c/")

    # The sender previewing doesn't count as an open.
    client.get(f"/api/c/{token}", params={"preview": "true"})
    assert next(
        d for d in client.get("/api/deliveries", headers=headers).json()["_data"]["deliveries"]
        if d["recipientName"] == "Ana"
    )["openedAt"] is None

    # The recipient opens it: no account needed.
    received = client.get(f"/api/c/{token}").json()["_data"]["receivedCard"]
    assert received["senderName"] == "Sam"
    assert received["recipientName"] == "Ana"
    assert received["card"]["frontText"] == "Merry Christmas"
    assert received["card"]["links"] == {}
    assert received["repliesLeft"] == 3

    reply = client.post(f"/api/c/{token}/replies", json={"message": "Thank you!! 🎅"})
    assert reply.status_code == 201
    assert emails.sent[-1].subject == "Ana replied to your card 💌"

    ana = next(
        d for d in client.get("/api/deliveries", headers=headers).json()["_data"]["deliveries"]
        if d["recipientName"] == "Ana"
    )
    assert ana["openedAt"] is not None
    assert [r["message"] for r in ana["replies"]] == ["Thank you!! 🎅"]

    # Duplicate makes a new editable draft.
    copy = client.post(f"/api/cards/{card['id']}/duplicate", headers=headers).json()["_data"]["card"]
    assert copy["status"] == "DRAFT"
    assert copy["id"] != card["id"]


def test_euro_pricing(client):
    headers = guest_headers()
    card = create_card(client, headers)
    order = client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "EUR", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=headers).json()["_data"]["order"]
    assert order["currency"] == "EUR"
    assert order["totalAmount"] == 2.99


def test_checkout_validation(client):
    headers = guest_headers()
    card = create_card(client, headers)
    base = {"currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com"}

    dupes = client.post(f"/api/cards/{card['id']}/checkout", json={
        **base, "recipients": [{"name": "A", "email": "a@x.com"}, {"name": "B", "email": "A@x.com"}],
    }, headers=headers)
    assert dupes.status_code in (400, 422)

    bad_currency = client.post(f"/api/cards/{card['id']}/checkout", json={
        **base, "currency": "USD", "recipients": [{"name": "A", "email": "a@x.com"}],
    }, headers=headers)
    assert bad_currency.status_code == 422

    too_many = client.post(f"/api/cards/{card['id']}/checkout", json={
        **base, "recipients": [{"name": f"P{i}", "email": f"p{i}@x.com"} for i in range(26)],
    }, headers=headers)
    assert too_many.status_code == 422


def test_scheduled_cards_wait_and_can_be_cancelled(client, emails, monkeypatch):
    headers = guest_headers()
    card = create_card(client, headers)
    christmas = (datetime.now(timezone.utc) + timedelta(days=3)).replace(microsecond=0)
    order = client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "sendAt": christmas.isoformat().replace("+00:00", "Z"),
        "recipients": [{"name": "Ana", "email": "ana@example.com"}, {"name": "Ben", "email": "ben@example.com"}],
    }, headers=headers).json()["_data"]["order"]

    assert {r["status"] for r in order["recipients"]} == {"SCHEDULED"}
    assert [m.subject for m in emails.sent] == ["Your eCards order: O Christmas Tree"]

    deliveries = client.get("/api/deliveries", headers=headers).json()["_data"]["deliveries"]
    ben = next(d for d in deliveries if d["recipientName"] == "Ben")
    cancelled = client.post(ben["links"]["cancelDelivery"]["href"], headers=headers).json()
    assert cancelled["_data"]["delivery"]["status"] == "CANCELLED"
    assert client.get(f"/api/c/{ben['viewPath'].removeprefix('/c/')}").status_code == 404

    # The cron endpoint is off without a secret, and checks it when set.
    assert client.post("/api/jobs/dispatch").status_code == 404
    monkeypatch.setenv("CRON_SECRET", "s3cret")
    assert client.post("/api/jobs/dispatch", headers={"X-Cron-Secret": "wrong"}).status_code == 403
    assert client.post("/api/jobs/dispatch", headers={"X-Cron-Secret": "s3cret"}).json() == {"sent": 0}


def test_dispatcher_sends_due_cards(client, emails):
    import asyncio

    from core.background import BackgroundConnection
    from deliveries.dispatcher import build_dispatcher

    headers = guest_headers()
    card = create_card(client, headers)
    later = datetime.now(timezone.utc) + timedelta(hours=2)
    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "sendAt": later.isoformat(),
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=headers)

    dispatcher = build_dispatcher(BackgroundConnection(), emails)
    assert asyncio.run(dispatcher.dispatch_due()) == 0
    assert asyncio.run(dispatcher.dispatch_due(now=later + timedelta(minutes=1))) == 1
    assert asyncio.run(dispatcher.dispatch_due(now=later + timedelta(minutes=2))) == 0
    assert emails.sent[-1].to == ("ana@example.com",)


def test_admin_routes_need_the_admin_role(client):
    assert client.get("/api/admin/orders", headers=guest_headers()).status_code == 403
