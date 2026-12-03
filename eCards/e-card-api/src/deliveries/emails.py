"""
The emails eCards sends. Email clients run no JavaScript, so a card email
can't hold the 3D card: it shows a still preview (the front picture when
there is one, otherwise the design's colours and greeting) and a big
"Open your card" button to the viewer.

Every email is in the card's language (see email_text.py), and every value
from a user is escaped before it goes into HTML.
"""
from datetime import datetime
from html import escape
from typing import Any, Optional

from wiltech_labs_core import EmailMessage

from core.language import DEFAULT_LANGUAGE, Language
from core.money import format_amount
from deliveries.email_text import format_date, t

# The emoji shown for each occasion (the words come from email_text.py).
OCCASION_EMOJI = {"CHRISTMAS": "🎄", "NEW_YEAR": "🎆"}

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


def _layout(title: str, body: str, language: Language, background: str = "#f4f1ea", footer: str = "") -> str:
    return (
        f"<!doctype html><html lang=\"{language.value}\"><head><meta charset=\"utf-8\"><title>{escape(title)}</title></head>"
        f"<body style=\"margin:0;padding:24px 12px;background:{background};font-family:{FONT_STACK};color:#222\">"
        f"<table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\"><tr><td align=\"center\">"
        f"<table role=\"presentation\" width=\"100%\" style=\"max-width:520px;background:#ffffff;border-radius:16px;"
        f"overflow:hidden\" cellpadding=\"0\" cellspacing=\"0\">{body}</table>"
        f"<p style=\"font-size:12px;color:#777;margin:16px 0 0\">{escape(t(language, 'footer.sent_with'))}{footer}</p>"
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
    occasion: str = "CHRISTMAS",
    language: Language = DEFAULT_LANGUAGE,
) -> EmailMessage:
    colours = _palette(template_config)
    emoji = OCCASION_EMOJI.get(occasion, "🎄")
    kind = t(language, f"kind.{occasion}" if occasion in OCCASION_EMOJI else "kind.CHRISTMAS")
    subject = t(language, "card.subject", sender=sender_name, kind=kind, emoji=emoji)

    if front_image_url:
        preview = (
            f"<img src=\"{escape(front_image_url)}\" alt=\"{escape(front_text)}\" width=\"260\" "
            f"style=\"display:block;margin:0 auto 16px;max-width:100%;border-radius:8px\">"
        )
    else:
        preview = f"<div style=\"font-size:56px;line-height:1;margin-bottom:12px\">{emoji}</div>"

    note_from = t(language, "card.note_from", sender=sender_name)
    note = (
        f"<tr><td style=\"padding:20px 28px 0\"><p style=\"margin:0 0 6px;color:#555\">{escape(note_from)}</p>"
        f"{_paragraphs(personal_message)}</td></tr>"
        if personal_message else ""
    )
    dear = t(language, "card.dear", name=recipient_name)
    sent_you = t(language, "card.sent_you", sender=sender_name, kind=kind)
    open_card = t(language, "card.open")

    body = (
        f"<tr><td style=\"background:{colours['sky']};padding:28px 24px;text-align:center\">"
        f"<div style=\"background:{colours['cover']};color:{colours['coverText']};border:3px solid {colours['accent']};"
        f"border-radius:12px;padding:28px 18px;max-width:300px;margin:0 auto\">{preview}"
        f"<div style=\"font-size:26px\">{escape(front_text)}</div></div></td></tr>"
        f"<tr><td style=\"padding:24px 28px 0;font-size:17px\"><p style=\"margin:0\">{escape(dear)}</p>"
        f"<p style=\"margin:12px 0 0\">{escape(sent_you)}</p></td></tr>"
        f"{note}"
        f"<tr><td align=\"center\" style=\"padding:24px 28px 32px\">"
        f"<a href=\"{escape(view_url)}\" style=\"display:inline-block;background:{colours['cover']};"
        f"color:{colours['coverText']};text-decoration:none;font-size:18px;padding:14px 28px;border-radius:999px\">"
        f"{escape(open_card)}</a></td></tr>"
    )

    text = (
        f"{dear}\n\n{sent_you}\n\n"
        + (f"{note_from}\n{personal_message}\n\n" if personal_message else "")
        + t(language, "card.open_text", url=view_url) + "\n"
        + "\n" + t(language, "card.opt_out_text", url=unsubscribe_url) + "\n"
    )
    # Every card email lets the recipient stop cards from this sender, or from eCards altogether.
    footer = (
        f" · <a href=\"{escape(unsubscribe_url)}\" style=\"color:#777\">"
        f"{t(language, 'card.opt_out', sender=escape(sender_name))}</a>"
    )

    return EmailMessage(
        to=(recipient_email,),
        subject=subject,
        html=_layout(subject, body, language, footer=footer),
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
    deliver_at: Optional[datetime],
    order_url: str,
    language: Language = DEFAULT_LANGUAGE,
) -> EmailMessage:
    """`deliver_at` is when the cards go out (UTC), or None for straight away."""
    subject = t(language, "receipt.subject", title=card_title)
    when = (
        t(language, "receipt.now")
        if deliver_at is None
        else t(language, "receipt.later", date=format_date(language, deliver_at), time=deliver_at.strftime("%H:%M"))
    )
    total = t(language, "receipt.total", amount=format_amount(total_minor, currency))
    rows = "".join(f"<li>{escape(name)} &lt;{escape(email)}&gt;</li>" for name, email in recipients)
    paid_html = escape(t(language, "receipt.paid", title="\0", when=when)).replace(
        "\0", f"<strong>{escape(card_title)}</strong>"
    )
    body = (
        f"<tr><td style=\"padding:28px\"><h1 style=\"font-size:22px;margin:0 0 12px\">"
        f"{escape(t(language, 'receipt.thanks', name=sender_name))}</h1>"
        f"<p>{paid_html}</p>"
        f"<p>{escape(t(language, 'receipt.recipients', count=quantity))}</p><ul>{rows}</ul>"
        f"<p><strong>{escape(total)}</strong></p>"
        f"<p><a href=\"{escape(order_url)}\">{escape(t(language, 'receipt.view'))}</a></p></td></tr>"
    )
    text = (
        f"{t(language, 'receipt.thanks', name=sender_name)}\n\n"
        f"{t(language, 'receipt.paid', title=f'“{card_title}”', when=when)}\n"
        f"{t(language, 'receipt.recipients', count=quantity)} "
        f"{', '.join(f'{name} <{email}>' for name, email in recipients)}\n"
        f"{total}\n\n{t(language, 'receipt.view_text', url=order_url)}\n"
    )
    return EmailMessage(
        to=(sender_email,),
        subject=subject,
        html=_layout(subject, body, language),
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
    language: Language = DEFAULT_LANGUAGE,
) -> EmailMessage:
    subject = t(language, "reply.subject", name=recipient_name)
    body = (
        f"<tr><td style=\"padding:28px\"><h1 style=\"font-size:22px;margin:0 0 12px\">{escape(subject)}</h1>"
        f"<p style=\"color:#555\">{escape(t(language, 'reply.about', title=card_title))}</p>"
        f"<blockquote style=\"margin:0;padding:12px 16px;border-left:4px solid #b3121f;background:#fbf6ef\">"
        f"{_paragraphs(message)}</blockquote>"
        f"<p style=\"margin-top:20px\"><a href=\"{escape(dashboard_url)}\">{escape(t(language, 'reply.see_all'))}</a></p>"
        f"</td></tr>"
    )
    text = (
        f"{subject}\n{t(language, 'reply.about', title=card_title)}\n\n{message}\n\n"
        f"{t(language, 'reply.see_all_text', url=dashboard_url)}\n"
    )
    return EmailMessage(
        to=(sender_email,),
        subject=subject,
        html=_layout(subject, body, language),
        text=text,
        tags={"type": "reply"},
        idempotency_key=f"reply-{reply_id}",
    )
