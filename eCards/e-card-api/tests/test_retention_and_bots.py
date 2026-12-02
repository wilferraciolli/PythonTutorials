"""Data retention (privacy.retention) and Turnstile on guest checkouts."""
import asyncio
from datetime import timedelta

from conftest import ANIMATED_GIF, guest_headers
from wiltech_labs_core import TurnstileResult, get_turnstile
from wiltech_labs_rest import utc_now

from core.background import BackgroundConnection
from main import app
from privacy.retention import CARD_RETENTION_DAYS, GUEST_DRAFT_RETENTION_DAYS, build_retention


def new_card(client, headers) -> dict:
    template_id = client.get("/api/templates").json()["_data"]["templates"][0]["id"]
    return client.post("/api/cards", json={"templateId": template_id}, headers=headers).json()["_data"]["card"]


def buy(client, headers, card):
    return client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com", "personalMessage": "See you soon"}],
    }, headers=headers)


def run_retention(days_later: int):
    return asyncio.run(build_retention(BackgroundConnection()).run(now=utc_now() + timedelta(days=days_later)))


def test_a_bought_card_is_cleared_a_year_after_delivery(client):
    guest = guest_headers()
    media = client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest).json()["_data"]["media"]
    card = new_card(client, guest)
    client.put(f"/api/cards/{card['id']}", json={"frontMediaId": media["id"], "insideMessage": "Private words"}, headers=guest)
    buy(client, guest, card)
    token = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]["viewPath"][3:]
    client.post(f"/api/c/{token}/replies", json={"message": "Thanks!"})

    # Not yet: within the year nothing changes.
    assert run_retention(CARD_RETENTION_DAYS - 5).cards_cleared == 0
    assert client.get(f"/api/c/{token}").status_code == 200

    result = run_retention(CARD_RETENTION_DAYS + 5)
    assert result.cards_cleared == 1
    assert result.uploads_deleted == 1

    cleared = client.get(f"/api/cards/{card['id']}", headers=guest).json()["_data"]["card"]
    assert (cleared["status"], cleared["insideMessage"], cleared["frontMedia"]) == ("EXPIRED", "", None)
    assert client.get(f"/api/c/{token}").status_code == 404
    delivery = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]
    assert (delivery["status"], delivery["personalMessage"], delivery["replies"]) == ("EXPIRED", None, [])
    # The order stays, as an accounting record.
    assert len(client.get("/api/orders", headers=guest).json()["_data"]["orders"]) == 1
    assert client.get(media["links"]["content"]["href"]).status_code == 404


def test_scheduled_cards_are_never_cleared(client):
    guest = guest_headers()
    card = new_card(client, guest)
    send_at = (utc_now() + timedelta(days=400)).isoformat()
    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com", "sendAt": send_at,
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=guest)
    # (Scheduling is capped at a year ahead.)
    assert run_retention(CARD_RETENTION_DAYS + 5).cards_cleared == 0


def test_stale_guest_drafts_go_but_recent_ones_stay(client):
    guest = guest_headers()
    new_card(client, guest)
    assert run_retention(GUEST_DRAFT_RETENTION_DAYS - 5).drafts_deleted == 0
    assert run_retention(GUEST_DRAFT_RETENTION_DAYS + 5).drafts_deleted == 1
    assert client.get("/api/cards", headers=guest).json()["_data"]["cards"] == []


def test_retention_job_needs_the_cron_secret(client, monkeypatch):
    assert client.post("/api/jobs/retention").status_code == 404
    monkeypatch.setenv("CRON_SECRET", "s3cret")
    assert client.post("/api/jobs/retention", headers={"X-Cron-Secret": "nope"}).status_code == 403
    assert client.post("/api/jobs/retention", headers={"X-Cron-Secret": "s3cret"}).json() == {
        "cardsCleared": 0, "draftsDeleted": 0, "uploadsDeleted": 0,
    }


class FakeTurnstile:
    enabled = True

    async def verify(self, token, remote_ip=None, action=None):
        return TurnstileResult(success=token == "human" and action == "checkout")


def test_guests_must_pass_turnstile_to_check_out(client):
    app.dependency_overrides[get_turnstile] = lambda: FakeTurnstile()
    guest = guest_headers()
    card = new_card(client, guest)

    refused = buy(client, guest, card)
    assert refused.status_code == 403
    assert "not a robot" in refused.json()["detail"]
    assert buy(client, {**guest, "X-Turnstile-Token": "bot"}, card).status_code == 403
    assert buy(client, {**guest, "X-Turnstile-Token": "human"}, card).status_code == 201
