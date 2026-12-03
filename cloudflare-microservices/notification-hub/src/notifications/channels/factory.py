from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config, get_email_sender

from notifications.channels.base import Sender
from notifications.channels.senders import DiscordSender, EmailChannel, NtfySender, SlackSender, TelegramSender
from notifications.enums import Channel


def get_senders(request: HTTPConnection) -> dict[Channel, Sender]:
    """Every channel whose settings are present. Each setting is a secret except NTFY_URL."""
    senders: dict[Channel, Sender] = {}

    token, chat = get_config(request, "TELEGRAM_BOT_TOKEN"), get_config(request, "TELEGRAM_CHAT_ID")
    if token and chat:
        senders[Channel.TELEGRAM] = TelegramSender(token, chat)

    if webhook := get_config(request, "DISCORD_WEBHOOK_URL"):
        senders[Channel.DISCORD] = DiscordSender(webhook)

    if webhook := get_config(request, "SLACK_WEBHOOK_URL"):
        senders[Channel.SLACK] = SlackSender(webhook)

    if topic := get_config(request, "NTFY_TOPIC"):
        senders[Channel.NTFY] = NtfySender(get_config(request, "NTFY_URL") or "https://ntfy.sh", topic,
                                           get_config(request, "NTFY_TOKEN"))

    to = [address.strip() for address in (get_config(request, "EMAIL_TO") or "").split(",") if address.strip()]
    if to:
        senders[Channel.EMAIL] = EmailChannel(get_email_sender(request), tuple(to))

    return senders
