"""
Alerts go to the Notification Hub (step 8) over HTTP with its API key. A
failed alert is logged and never fails the check run: the state change is
still saved, and the hub's dedupe_key stops a retry storm.
"""
import logging
from typing import Optional, Protocol

import httpx

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 10


class Notifier(Protocol):
    async def notify(self, title: str, message: str, priority: str, dedupe_key: str,
                     url: Optional[str] = None) -> bool: ...


class NotificationHubNotifier:
    def __init__(self, base_url: str, api_key: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = base_url.rstrip("/") + "/api/notifications"
        self._headers = {"X-Api-Key": api_key}
        self._transport = transport

    async def notify(self, title: str, message: str, priority: str, dedupe_key: str,
                     url: Optional[str] = None) -> bool:
        body = {"title": title, "message": message, "priority": priority, "tags": ["uptime"],
                "dedupe_key": dedupe_key, "dedupe_minutes": 30}
        if url:
            body["url"] = url
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, json=body, headers=self._headers)
        except httpx.HTTPError as exc:
            logger.warning("Notification Hub unreachable: %r", exc)
            return False
        if response.status_code >= 400:
            logger.warning("Notification Hub refused the alert (%s): %s", response.status_code, response.text[:200])
            return False
        return True


class LogNotifier:
    """Used when NOTIFY_URL isn't set: alerts only go to the log."""

    async def notify(self, title: str, message: str, priority: str, dedupe_key: str,
                     url: Optional[str] = None) -> bool:
        logger.warning("ALERT (no NOTIFY_URL set): %s: %s", title, message)
        return False
