"""
The email sender for this app: wiltech-labs-core's (log / resend), plus an
`outbox` mode for local development that writes each email to OUTBOX_DIR as
an .html file you can open in a browser. Nothing is sent in outbox mode.
"""
import asyncio
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from starlette.requests import HTTPConnection
from wiltech_labs_core import EmailMessage, EmailSender, get_config, get_email_sender


class OutboxEmailSender:
    def __init__(self, folder: str) -> None:
        self._folder = Path(folder)

    async def send(self, message: EmailMessage) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        slug = re.sub(r"[^a-z0-9]+", "-", message.subject.lower()).strip("-")[:50] or "email"
        header = (
            "<div style=\"font:13px monospace;background:#222;color:#eee;padding:10px 14px\">"
            f"To: {escape(', '.join(message.to))}<br>Subject: {escape(message.subject)}"
            + (f"<br>Reply-To: {escape(message.reply_to)}" if message.reply_to else "")
            + "</div>"
        )
        path = self._folder / f"{stamp}-{slug}.html"

        def write() -> None:
            self._folder.mkdir(parents=True, exist_ok=True)
            path.write_text(header + message.html, encoding="utf-8")

        await asyncio.to_thread(write)


def get_app_email_sender(connection: HTTPConnection) -> EmailSender:
    """FastAPI dependency: `EMAIL_MODE=outbox` for local dev, else wiltech-labs-core's sender."""
    if (get_config(connection, "EMAIL_MODE", "log") or "log") == "outbox":
        return OutboxEmailSender(get_config(connection, "OUTBOX_DIR", "./outbox") or "./outbox")
    return get_email_sender(connection)
