import asyncio
import json

import httpx

from monitors.notifier import NotificationHubNotifier


def test_sends_to_the_notification_hub():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(201, json={})

    notifier = NotificationHubNotifier("https://hub.example.com/", "wtk_hub", httpx.MockTransport(handler))
    assert asyncio.run(notifier.notify("🔴 Site is DOWN", "HTTP 503", "HIGH", "uptime:1:DOWN:t", "https://site"))
    request = seen[0]
    assert str(request.url) == "https://hub.example.com/api/notifications"
    assert request.headers["x-api-key"] == "wtk_hub"
    assert json.loads(request.content) == {
        "title": "🔴 Site is DOWN", "message": "HTTP 503", "priority": "HIGH", "tags": ["uptime"],
        "dedupe_key": "uptime:1:DOWN:t", "dedupe_minutes": 30, "url": "https://site",
    }


def test_hub_failure_returns_false_instead_of_raising():
    notifier = NotificationHubNotifier("https://hub.example.com", "k",
                                       httpx.MockTransport(lambda r: httpx.Response(502, text="down")))
    assert asyncio.run(notifier.notify("t", "m", "HIGH", "k")) is False

    def boom(request):
        raise httpx.ConnectError("refused")

    unreachable = NotificationHubNotifier("https://hub.example.com", "k", httpx.MockTransport(boom))
    assert asyncio.run(unreachable.notify("t", "m", "HIGH", "k")) is False
