import json

import pytest
from starlette.requests import Request

from notifications.channels.factory import get_senders
from notifications.enums import Channel

NOTE = {"title": "Backup done", "message": "NAS backup finished in 12m", "url": "https://nas.local/backups",
        "tags": ["backup"]}


def send(client, key, body=None, expected=201):
    response = client.post("/api/notifications", json=body or NOTE, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client, channels):
    channels("slack")
    assert client.post("/api/notifications", json=NOTE).status_code == 401


def test_no_channel_configured_is_503(client, key):
    send(client, key, expected=503)


def test_sends_to_every_configured_channel(client, key, channels, endpoints, mailbox):
    channels("telegram", "discord", "slack", "ntfy", "email")
    body = send(client, key, dict(NOTE, priority="HIGH", message="Disk <90%> & rising"))
    notification = body["_data"]["notification"]
    assert notification["status"] == "SENT"
    assert [d["channel"] for d in notification["deliveries"]] == ["TELEGRAM", "DISCORD", "SLACK", "NTFY", "EMAIL"]
    assert all(d["status"] == "SENT" for d in notification["deliveries"])
    assert notification["links"]["self"]["href"] == f"/api/notifications/{notification['id']}"

    telegram = json.loads(endpoints["telegram"].requests[0].content)
    assert endpoints["telegram"].requests[0].url.path == "/bot123:SECRET/sendMessage"
    assert telegram["chat_id"] == "42" and telegram["parse_mode"] == "HTML"
    assert "Disk &lt;90%&gt; &amp; rising" in telegram["text"] and telegram["text"].startswith("⚠️ <b>Backup done</b>")

    discord = json.loads(endpoints["discord"].requests[0].content)
    assert discord["embeds"][0]["title"] == "Backup done" and discord["allowed_mentions"] == {"parse": []}

    slack = json.loads(endpoints["slack"].requests[0].content)
    assert "Disk &lt;90%&gt; &amp; rising" in slack["text"] and "<https://nas.local/backups|Open>" in slack["text"]

    ntfy = json.loads(endpoints["ntfy"].requests[0].content)
    assert ntfy == {"topic": "home-alerts", "title": "Backup done", "message": "Disk <90%> & rising",
                    "priority": 4, "tags": ["backup"], "click": "https://nas.local/backups"}
    assert endpoints["ntfy"].requests[0].headers["authorization"] == "Bearer tk_1"

    email = mailbox.sent[0]
    assert email.to == ("me@example.com",) and email.idempotency_key == f"notification-{notification['id']}"


def test_only_chosen_channels(client, key, channels, endpoints):
    channels("slack", "ntfy")
    notification = send(client, key, dict(NOTE, channels=["NTFY"]))["_data"]["notification"]
    assert [d["channel"] for d in notification["deliveries"]] == ["NTFY"]
    assert endpoints["slack"].requests == []


def test_unconfigured_channel_is_422(client, key, channels):
    channels("slack")
    assert "TELEGRAM" in send(client, key, dict(NOTE, channels=["TELEGRAM"]), expected=422)["detail"]


def test_partial_failure_is_reported(client, key, channels, endpoints):
    channels("slack", "discord")
    endpoints["discord"].status = 404
    body = send(client, key)
    notification = body["_data"]["notification"]
    assert notification["status"] == "PARTIAL"
    discord = next(d for d in notification["deliveries"] if d["channel"] == "DISCORD")
    assert discord["status"] == "FAILED" and "404" in discord["error"]
    assert body["_messages"] == [{"type": "WARNING", "value": "Not delivered to DISCORD; see `deliveries`."}]


def test_every_channel_failing_is_502_but_kept_in_history(client, key, channels, endpoints):
    channels("slack")
    endpoints["slack"].status = 500
    detail = send(client, key, expected=502)["detail"]
    history = client.get("/api/notifications", headers=key).json()["_data"]["notifications"]
    assert history[0]["status"] == "FAILED" and history[0]["id"] in detail


def test_errors_never_contain_the_telegram_token(client, key, channels, endpoints):
    channels("telegram")
    endpoints["telegram"].status = 401
    send(client, key, expected=502)
    delivery = client.get("/api/notifications", headers=key).json()["_data"]["notifications"][0]["deliveries"][0]
    assert "SECRET" not in delivery["error"]


def test_dedupe(client, key, channels, endpoints):
    channels("ntfy")
    alert = dict(NOTE, dedupe_key="site-down:example.com", dedupe_minutes=30)
    send(client, key, alert)
    second = send(client, key, alert)
    assert second["_data"]["notification"]["status"] == "SUPPRESSED"
    assert second["_messages"][0]["value"].startswith("Not sent: notification ")
    assert len(endpoints["ntfy"].requests) == 1

    send(client, key, dict(alert, dedupe_key="site-down:other.com"))
    assert len(endpoints["ntfy"].requests) == 2


def test_failed_sends_dont_block_a_retry(client, key, channels, endpoints):
    channels("ntfy")
    endpoints["ntfy"].status = 503
    alert = dict(NOTE, dedupe_key="k")
    send(client, key, alert, expected=502)
    endpoints["ntfy"].status = 200
    assert send(client, key, alert)["_data"]["notification"]["status"] == "SENT"


def test_history_and_get(client, key, channels):
    channels("slack")
    first = send(client, key)["_data"]["notification"]
    one = client.get(f"/api/notifications/{first['id']}", headers=key).json()["_data"]["notification"]
    assert one["title"] == "Backup done" and one["tags"] == ["backup"]
    assert client.get("/api/notifications/nope", headers=key).status_code == 404


@pytest.mark.parametrize("body", [
    {"title": "", "message": "x"},
    {"title": "t", "message": "x", "priority": "PANIC"},
    {"title": "t", "message": "x", "url": "javascript:alert(1)"},
    {"title": "t", "message": "x", "tags": ["a", "b", "c", "d", "e", "f"]},
    {"title": "t", "message": "x", "channels": ["PIGEON"]},
])
def test_validation(client, key, channels, body):
    channels("slack")
    send(client, key, body, expected=422)


def test_template_offers_only_configured_channels(client, key, channels):
    channels("slack", "ntfy")
    body = client.get("/api/notifications/template", headers=key).json()
    assert body["_data"]["notification"]["title"] == ""
    assert [v["id"] for v in body["_metadata"]["channels"]["values"]] == ["SLACK", "NTFY"]


def test_channels_endpoint(client, key, channels):
    channels("email")
    listed = {c["channel"]: c["configured"] for c in client.get("/api/channels", headers=key).json()["_data"]["channels"]}
    assert listed == {"TELEGRAM": False, "DISCORD": False, "SLACK": False, "NTFY": False, "EMAIL": True}


def test_factory_reads_settings(database_path, monkeypatch):
    request = Request({"type": "http", "headers": []})
    assert get_senders(request) == {}
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")
    monkeypatch.setenv("NTFY_TOPIC", "alerts")
    monkeypatch.setenv("EMAIL_TO", "a@example.com, b@example.com")
    senders = get_senders(request)
    assert list(senders) == [Channel.TELEGRAM, Channel.NTFY, Channel.EMAIL]
    assert senders[Channel.EMAIL].to == ("a@example.com", "b@example.com")
