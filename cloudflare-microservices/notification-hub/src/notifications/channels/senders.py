"""
The channels. Each is one HTTPS request to a free API, so they all run inside
a Worker (no SMTP, no long-lived connections).
"""
import html
from typing import Optional

import httpx
from wiltech_labs_core import EmailMessage, EmailSender

from notifications.channels.base import Note, post
from notifications.enums import Channel, Priority

_EMOJI = {Priority.LOW: "", Priority.NORMAL: "", Priority.HIGH: "⚠️ ", Priority.URGENT: "🚨 "}


class TelegramSender:
    """A bot message: https://core.telegram.org/bots/api#sendmessage"""
    channel = Channel.TELEGRAM

    def __init__(self, bot_token: str, chat_id: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        self.chat_id = chat_id
        self._transport = transport

    async def send(self, note: Note) -> None:
        text = f"{_EMOJI[note.priority]}<b>{html.escape(note.title)}</b>\n{html.escape(note.message)}"
        if note.url:
            text += f'\n<a href="{html.escape(note.url, quote=True)}">Open</a>'
        await post("Telegram", self._url, self._transport, json={
            "chat_id": self.chat_id, "text": text, "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "disable_notification": note.priority == Priority.LOW,
        })


class DiscordSender:
    """An incoming webhook with one embed: https://discord.com/developers/docs/resources/webhook"""
    channel = Channel.DISCORD
    _COLOURS = {Priority.LOW: 0x95A5A6, Priority.NORMAL: 0x3498DB, Priority.HIGH: 0xF39C12, Priority.URGENT: 0xE74C3C}

    def __init__(self, webhook_url: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = webhook_url
        self._transport = transport

    async def send(self, note: Note) -> None:
        embed = {"title": note.title[:256], "description": note.message[:4096], "color": self._COLOURS[note.priority]}
        if note.url:
            embed["url"] = note.url
        if note.tags:
            embed["footer"] = {"text": " · ".join(note.tags)}
        # allowed_mentions: a message can't ping @everyone, whatever it contains.
        await post("Discord", self._url, self._transport,
                   json={"embeds": [embed], "allowed_mentions": {"parse": []}})


class SlackSender:
    """An incoming webhook: https://api.slack.com/messaging/webhooks"""
    channel = Channel.SLACK

    def __init__(self, webhook_url: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = webhook_url
        self._transport = transport

    @staticmethod
    def _escape(text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    async def send(self, note: Note) -> None:
        text = f"{_EMOJI[note.priority]}*{self._escape(note.title)}*\n{self._escape(note.message)}"
        if note.url:
            text += f"\n<{note.url}|Open>"
        await post("Slack", self._url, self._transport, json={"text": text})


class NtfySender:
    """ntfy JSON publishing (https://docs.ntfy.sh/publish/#publish-as-json): push to phones, free."""
    channel = Channel.NTFY
    _PRIORITY = {Priority.LOW: 2, Priority.NORMAL: 3, Priority.HIGH: 4, Priority.URGENT: 5}

    def __init__(self, base_url: str, topic: str, token: Optional[str] = None,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = base_url.rstrip("/")
        self.topic = topic
        self._headers = {"Authorization": f"Bearer {token}"} if token else {}
        self._transport = transport

    async def send(self, note: Note) -> None:
        body = {"topic": self.topic, "title": note.title, "message": note.message,
                "priority": self._PRIORITY[note.priority], "tags": note.tags}
        if note.url:
            body["click"] = note.url
        await post("ntfy", self._url, self._transport, json=body, headers=self._headers)


class EmailChannel:
    """Email through wiltech-labs-core's sender (Resend over HTTPS; EMAIL_MODE=log only logs)."""
    channel = Channel.EMAIL

    def __init__(self, sender: EmailSender, to: tuple[str, ...]) -> None:
        self._sender = sender
        self.to = to

    async def send(self, note: Note) -> None:
        link_html = f'<p><a href="{html.escape(note.url, quote=True)}">Open</a></p>' if note.url else ""
        await self._sender.send(EmailMessage(
            to=self.to,
            subject=f"{_EMOJI[note.priority]}{note.title}",
            html=f"<h2>{html.escape(note.title)}</h2><p>{html.escape(note.message).replace(chr(10), '<br>')}</p>{link_html}",
            text=note.message + (f"\n\n{note.url}" if note.url else ""),
            tags={"priority": note.priority.value},
            idempotency_key=f"notification-{note.id}",  # a retry never emails twice
        ))
