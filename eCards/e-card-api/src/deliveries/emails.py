"""
The emails eCards sends. Email clients run no JavaScript, so a card email
can't hold the 3D card: it shows a still preview (the front picture when
there is one, otherwise the design's colours and greeting) and a big
"Open your card" button to the viewer.

Every value from a user is escaped before it goes into HTML.
"""
from html import escape
from typing import Any, Optional

from wiltech_labs_core import EmailMessage

from core.money import format_amount

FONT_STACK = "Georgia, 'Times New Roman', serif"


def _palette(config: dict[str, Any]) -> dict[str, str]:
    palette = config.get("palette") or {}
    return {
        "cover": palette.get("cover", "#0f5132"),
        "coverText": palette.get("coverText", "#ffffff"),
        "accent": palette.get("accent", "#f4c542"),
        "sky": palette.get("sky", "#0a1f17"),
    }


def _paragraphs(text: str) -> str:
    return "".join(f"<p style=\"margin:0 0 12px\">{escape(line)}</p>" for line in text.splitlines() if line.strip())


def _layout(title: str, body: str, background: str = "#f4f1ea", footer: str = "") -> str:
    return (
        f"<!doctype html><html><head><meta charset=\"utf-8\"><title>{escape(title)}</title></head>"
        f"<body style=\"margin:0;padding:24px 12px;background:{background};font-family:{FONT_STACK};color:#222\">"
        f"<table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\"><tr><td align=\"center\">"
        f"<table role=\"presentation\" width=\"100%\" style=\"max-width:520px;background:#ffffff;border-radius:16px;"
        f"overflow:hidden\" cellpadding=\"0\" cellspacing=\"0\">{body}</table>"
        f"<p style=\"font-size:12px;color:#777;margin:16px 0 0\">Sent with eCards{footer}</p>"
        f"</td></tr></table></body></html>"
    )


def card_email(
    *,
    delivery_id: str,
    recipient_name: str,
    recipient_email: str,
    sender_name: str,
    sender_email: str,
    front_text: str,
    personal_message: Optional[str],
    template_config: dict[str, Any],
    front_image_url: Optional[str],
    view_url: str,
    unsubscribe_url: str,
) -> EmailMessage:
    colours = _palette(template_config)
    subject = f"{sender_name} sent you a Christmas card 🎄"

    if front_image_url:
        preview = (
            f"<img src=\"{escape(front_image_url)}\" alt=\"{escape(front_text)}\" width=\"260\" "
            f"style=\"display:block;margin:0 auto 16px;max-width:100%;border-radius:8px\">"
        )
    else:
        preview = "<div style=\"font-size:56px;line-height:1;margin-bottom:12px\">🎄</div>"

    note = (
        f"<tr><td style=\"padding:20px 28px 0\"><p style=\"margin:0 0 6px;color:#555\">A note from "
        f"{escape(sender_name)}:</p>{_paragraphs(personal_message)}</td></tr>"
        if personal_message else ""
    )

    body = (
        f"<tr><td style=\"background:{colours['sky']};padding:28px 24px;text-align:center\">"
        f"<div style=\"background:{colours['cover']};color:{colours['coverText']};border:3px solid {colours['accent']};"
        f"border-radius:12px;padding:28px 18px;max-width:300px;margin:0 auto\">{preview}"
        f"<div style=\"font-size:26px\">{escape(front_text)}</div></div></td></tr>"
        f"<tr><td style=\"padding:24px 28px 0;font-size:17px\"><p style=\"margin:0\">Dear {escape(recipient_name)},</p>"
        f"<p style=\"margin:12px 0 0\">{escape(sender_name)} has sent you an animated 3D Christmas card.</p></td></tr>"
        f"{note}"
        f"<tr><td align=\"center\" style=\"padding:24px 28px 32px\">"
        f"<a href=\"{escape(view_url)}\" style=\"display:inline-block;background:{colours['cover']};"
        f"color:{colours['coverText']};text-decoration:none;font-size:18px;padding:14px 28px;border-radius:999px\">"
        f"Open your card</a></td></tr>"
    )

    text = (
        f"Dear {recipient_name},\n\n{sender_name} has sent you an animated 3D Christmas card.\n\n"
        + (f"A note from {sender_name}:\n{personal_message}\n\n" if personal_message else "")
        + f"Open your card: {view_url}\n"
        + f"\nDon't want cards like this? {unsubscribe_url}\n"
    )
    # Every card email lets the recipient stop cards from this sender, or from eCards altogether.
    footer = (
        f" · <a href=\"{escape(unsubscribe_url)}\" style=\"color:#777\">"
        f"Don't want cards from {escape(sender_name)}?</a>"
    )

    return EmailMessage(
        to=(recipient_email,),
        subject=subject,
        html=_layout(subject, body, footer=footer),
        text=text,
        reply_to=sender_email,
        tags={"type": "card"},
        idempotency_key=f"card-delivery-{delivery_id}",
    )


def receipt_email(
    *,
    order_id: str,
    sender_name: str,
    sender_email: str,
    card_title: str,
    quantity: int,
    total_minor: int,
    currency,
    recipients: list[tuple[str, str]],
    scheduled_text: str,
    order_url: str,
) -> EmailMessage:
    subject = f"Your eCards order: {card_title}"
    rows = "".join(
        f"<li>{escape(name)} &lt;{escape(email)}&gt;</li>" for name, email in recipients
    )
    body = (
        f"<tr><td style=\"padding:28px\"><h1 style=\"font-size:22px;margin:0 0 12px\">Thank you, {escape(sender_name)}!</h1>"
        f"<p>Your card <strong>{escape(card_title)}</strong> is paid for and {escape(scheduled_text)}.</p>"
        f"<p>Recipients ({quantity}):</p><ul>{rows}</ul>"
        f"<p><strong>Total paid: {escape(format_amount(total_minor, currency))}</strong></p>"
        f"<p><a href=\"{escape(order_url)}\">View your order and see when each card is opened</a></p></td></tr>"
    )
    text = (
        f"Thank you, {sender_name}!\n\nYour card \"{card_title}\" is paid for and {scheduled_text}.\n"
        f"Recipients: {', '.join(f'{name} <{email}>' for name, email in recipients)}\n"
        f"Total paid: {format_amount(total_minor, currency)}\n\nYour order: {order_url}\n"
    )
    return EmailMessage(
        to=(sender_email,),
        subject=subject,
        html=_layout(subject, body),
        text=text,
        tags={"type": "receipt"},
        idempotency_key=f"receipt-{order_id}",
    )


def reply_email(
    *,
    reply_id: str,
    sender_email: str,
    recipient_name: str,
    card_title: str,
    message: str,
    dashboard_url: str,
) -> EmailMessage:
    subject = f"{recipient_name} replied to your card 💌"
    body = (
        f"<tr><td style=\"padding:28px\"><h1 style=\"font-size:22px;margin:0 0 12px\">{escape(subject)}</h1>"
        f"<p style=\"color:#555\">About “{escape(card_title)}”:</p>"
        f"<blockquote style=\"margin:0;padding:12px 16px;border-left:4px solid #b3121f;background:#fbf6ef\">"
        f"{_paragraphs(message)}</blockquote>"
        f"<p style=\"margin-top:20px\"><a href=\"{escape(dashboard_url)}\">See all your sent cards</a></p></td></tr>"
    )
    text = f"{recipient_name} replied to your card \"{card_title}\":\n\n{message}\n\nYour cards: {dashboard_url}\n"
    return EmailMessage(
        to=(sender_email,),
        subject=subject,
        html=_layout(subject, body),
        text=text,
        tags={"type": "reply"},
        idempotency_key=f"reply-{reply_id}",
    )
