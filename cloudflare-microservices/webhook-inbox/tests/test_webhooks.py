import asyncio
import base64
import hashlib
import hmac
import json
import time
from datetime import timedelta

import pytest
from wiltech_labs_rest import utc_now

from webhooks.enums import Verification
from webhooks.signatures import verify

PAYLOAD = json.dumps({"type": "invoice.paid", "id": "evt_1"}).encode()


def create_inbox(client, key, expected=201, **body):
    body.setdefault("name", "Stripe")
    response = client.post("/api/inboxes", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response.json()["_data"]["inbox"] if expected == 201 else response.json()


def path_of(inbox) -> str:
    return inbox["capture_url"].removeprefix("https://hooks.example.com")


def events(client, key, inbox):
    return client.get(f"/api/inboxes/{inbox['id']}/events", headers=key).json()["_data"]["events"]


def stripe_header(secret: str, body: bytes, timestamp: int | None = None) -> str:
    timestamp = timestamp or int(time.time())
    signature = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={signature}"


# --- Inboxes ------------------------------------------------------------------

def test_inbox_never_shows_its_secret(client, key):
    inbox = create_inbox(client, key, verification="STRIPE", signing_secret="whsec_test")
    assert inbox["capture_url"].startswith("https://hooks.example.com/hooks/") and len(path_of(inbox)) > 30
    assert inbox["has_signing_secret"] is True and "signing_secret" not in inbox
    # PUT without the secret keeps it.
    updated = client.put(f"/api/inboxes/{inbox['id']}", json={"name": "Renamed", "verification": "STRIPE"},
                         headers=key).json()["_data"]["inbox"]
    assert updated["has_signing_secret"] is True and updated["capture_url"] == inbox["capture_url"]


@pytest.mark.parametrize("body", [
    {"verification": "GITHUB"},                                  # needs a secret
    {"forward_url": "http://localhost:3000/hook"},
    {"forward_url": "http://10.0.0.5/hook"},
    {"forward_url": "ftp://example.com"},
])
def test_inbox_validation(client, key, body):
    create_inbox(client, key, expected=422, **body)


def test_other_keys_cannot_see_inboxes_or_events(client, key, other_key):
    inbox = create_inbox(client, key)
    client.post(path_of(inbox), content=PAYLOAD)
    event_id = events(client, key, inbox)[0]["id"]
    assert client.get(f"/api/inboxes/{inbox['id']}", headers=other_key).status_code == 404
    assert client.get(f"/api/events/{event_id}", headers=other_key).status_code == 404


# --- Capture ------------------------------------------------------------------

def test_capture_stores_everything_and_redacts_credentials(client, key):
    inbox = create_inbox(client, key)
    response = client.post(path_of(inbox) + "?source=test", content=PAYLOAD,
                           headers={"Content-Type": "application/json", "Authorization": "Bearer secret",
                                    "X-Custom": "yes"})
    assert response.status_code == 200 and response.json()["received"] is True
    listed = events(client, key, inbox)
    assert listed[0]["forward_status"] == "NONE" and listed[0]["size_bytes"] == len(PAYLOAD) and "body" not in listed[0]
    event = client.get(f"/api/events/{listed[0]['id']}", headers=key).json()["_data"]["event"]
    assert json.loads(event["body"]) == {"type": "invoice.paid", "id": "evt_1"}
    assert event["headers"]["authorization"] == "[redacted]" and event["headers"]["x-custom"] == "yes"
    assert event["query"] == "source=test" and event["signature_valid"] is None


def test_binary_body_is_kept_as_base64(client, key):
    inbox = create_inbox(client, key)
    client.post(path_of(inbox), content=b"\xff\xfe\x00binary")
    event = client.get(f"/api/events/{events(client, key, inbox)[0]['id']}", headers=key).json()["_data"]["event"]
    assert event["body_encoding"] == "BASE64" and base64.b64decode(event["body"]) == b"\xff\xfe\x00binary"


def test_unknown_url_and_too_large(client, key):
    assert client.post("/hooks/nope", content=b"x").status_code == 404
    inbox = create_inbox(client, key)
    assert client.post(path_of(inbox), content=b"x" * (1024 * 1024 + 1)).status_code == 413


def test_bad_signature_is_401_but_stored_and_never_relayed(client, key, target):
    inbox = create_inbox(client, key, verification="STRIPE", signing_secret="whsec_test",
                         forward_url="https://app.example.com/webhooks/stripe")
    response = client.post(path_of(inbox), content=PAYLOAD, headers={"Stripe-Signature": "t=1,v1=bad"})
    assert response.status_code == 401
    event = events(client, key, inbox)[0]
    assert event["signature_valid"] is False and event["forward_status"] == "REJECTED"
    assert target.requests == []
    assert client.post(f"/api/events/{event['id']}/replays", headers=key).status_code == 409


# --- Relay --------------------------------------------------------------------

def test_valid_stripe_event_is_relayed_with_its_signature(client, key, target):
    inbox = create_inbox(client, key, verification="STRIPE", signing_secret="whsec_test",
                         forward_url="https://app.example.com/webhooks/stripe")
    header = stripe_header("whsec_test", PAYLOAD)
    assert client.post(path_of(inbox), content=PAYLOAD,
                       headers={"Stripe-Signature": header, "Content-Type": "application/json"}).status_code == 200
    relayed = target.requests[0]
    assert str(relayed.url) == "https://app.example.com/webhooks/stripe" and relayed.content == PAYLOAD
    assert relayed.headers["stripe-signature"] == header and relayed.headers["content-type"] == "application/json"
    assert relayed.headers["x-webhook-event-id"] == events(client, key, inbox)[0]["id"]
    assert events(client, key, inbox)[0]["forward_status"] == "DELIVERED"


def test_failed_relay_is_retried_on_schedule_then_gives_up(client, key, service, target):
    target.status = 503
    inbox = create_inbox(client, key, forward_url="https://app.example.com/hook")
    client.post(path_of(inbox), content=PAYLOAD)
    event = events(client, key, inbox)[0]
    assert event["forward_status"] == "FAILED" and event["forward_attempts"] == 1
    assert event["last_forward_error"] == "Target answered 503"

    assert asyncio.run(service.run()).retried == 0                        # not due yet (1 minute)
    for minutes in (2, 10, 40, 200):                                      # 1, 5, 30, 120 minutes later
        asyncio.run(service.run(now=utc_now() + timedelta(minutes=minutes)))
    event = events(client, key, inbox)[0]
    assert event["forward_status"] == "GAVE_UP" and event["forward_attempts"] == 5
    assert len(target.requests) == 5


def test_retry_succeeds_and_replay(client, key, service, target):
    target.status = 500
    inbox = create_inbox(client, key, forward_url="https://app.example.com/hook")
    client.post(path_of(inbox), content=PAYLOAD)
    target.status = 200
    result = asyncio.run(service.run(now=utc_now() + timedelta(minutes=2)))
    assert (result.retried, result.delivered) == (1, 1)
    event_id = events(client, key, inbox)[0]["id"]
    replayed = client.post(f"/api/events/{event_id}/replays", headers=key).json()["_data"]["event"]
    assert replayed["forward_status"] == "DELIVERED" and len(target.requests) == 3


def test_runs_endpoint(client, key):
    assert client.post("/api/runs", headers=key).json()["_data"]["run"]["retried"] == 0


# --- Signatures (units) -------------------------------------------------------

def test_github_and_generic_hmac():
    digest = hmac.new(b"s3cret", PAYLOAD, hashlib.sha256).hexdigest()
    assert verify(Verification.GITHUB, "s3cret", None, {"x-hub-signature-256": f"sha256={digest}"}, PAYLOAD)
    assert not verify(Verification.GITHUB, "s3cret", None, {"x-hub-signature-256": f"sha256={digest}"}, PAYLOAD + b" ")
    assert verify(Verification.HMAC_SHA256, "s3cret", "X-Shopify-Hmac", {"x-shopify-hmac": digest}, PAYLOAD)
    assert not verify(Verification.HMAC_SHA256, "s3cret", None, {}, PAYLOAD)


def test_stripe_timestamp_tolerance():
    old = stripe_header("whsec_x", PAYLOAD, int(time.time()) - 600)
    assert verify(Verification.STRIPE, "whsec_x", None, {"stripe-signature": old}, PAYLOAD) is False
    fresh = stripe_header("whsec_x", PAYLOAD)
    assert verify(Verification.STRIPE, "whsec_x", None, {"stripe-signature": fresh}, PAYLOAD) is True


def test_svix():
    secret = "whsec_" + base64.b64encode(b"svix-test-key").decode()
    timestamp = str(int(time.time()))
    signed = f"msg_1.{timestamp}.".encode() + PAYLOAD
    signature = base64.b64encode(hmac.new(b"svix-test-key", signed, hashlib.sha256).digest()).decode()
    headers = {"svix-id": "msg_1", "svix-timestamp": timestamp, "svix-signature": f"v1,{signature}"}
    assert verify(Verification.SVIX, secret, None, headers, PAYLOAD) is True
    assert verify(Verification.SVIX, secret, None, {**headers, "svix-id": "msg_2"}, PAYLOAD) is False
    assert verify(Verification.NONE, None, None, {}, PAYLOAD) is None
