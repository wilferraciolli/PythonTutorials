"""
Every sentence eCards emails, in each language it speaks. A card's emails use
the card's language: the recipient gets the card email in it, and the sender
gets the receipt and reply notifications in it too.

Placeholders are str.format fields. Values from users are escaped by the
caller (emails.py), never here.
"""
from datetime import datetime

from core.language import Language
from core.money import CURRENCY_SYMBOLS, Currency, from_minor

TEXT: dict[Language, dict[str, str]] = {
    Language.EN_GB: {
        "kind.CHRISTMAS": "Christmas card",
        "kind.NEW_YEAR": "New Year card",
        "card.subject": "{sender} sent you a {kind} {emoji}",
        "card.dear": "Dear {name},",
        "card.sent_you": "{sender} has sent you an animated 3D {kind}.",
        "card.note_from": "A note from {sender}:",
        "card.open": "Open your card",
        "card.open_text": "Open your card: {url}",
        "card.opt_out": "Don't want cards from {sender}?",
        "card.opt_out_text": "Don't want cards like this? {url}",
        "footer.sent_with": "Sent with eCards",
        "receipt.subject": "Your eCards order: {title}",
        "receipt.thanks": "Thank you, {name}!",
        "receipt.paid": "Your card {title} is paid for and {when}.",
        "receipt.now": "is on its way now",
        "receipt.later": "will be delivered on {date} at {time} UTC",
        "receipt.recipients": "Recipients ({count}):",
        "receipt.total": "Total paid: {amount}",
        "receipt.view": "View your order and see when each card is opened",
        "receipt.view_text": "Your order: {url}",
        "reply.subject": "{name} replied to your card 💌",
        "reply.about": "About “{title}”:",
        "reply.see_all": "See all your sent cards",
        "reply.see_all_text": "Your cards: {url}",
    },
    Language.PT_BR: {
        "kind.CHRISTMAS": "cartão de Natal",
        "kind.NEW_YEAR": "cartão de Ano Novo",
        "card.subject": "{sender} enviou um {kind} para você {emoji}",
        "card.dear": "Para {name},",
        "card.sent_you": "{sender} enviou para você um {kind} animado em 3D.",
        "card.note_from": "Um recado de {sender}:",
        "card.open": "Abrir o seu cartão",
        "card.open_text": "Abra o seu cartão: {url}",
        "card.opt_out": "Não quer receber cartões de {sender}?",
        "card.opt_out_text": "Não quer receber cartões como este? {url}",
        "footer.sent_with": "Enviado com eCards",
        "receipt.subject": "Seu pedido eCards: {title}",
        "receipt.thanks": "Obrigado, {name}!",
        "receipt.paid": "Seu cartão {title} está pago e {when}.",
        "receipt.now": "já está a caminho",
        "receipt.later": "será entregue em {date} às {time} (UTC)",
        "receipt.recipients": "Destinatários ({count}):",
        "receipt.total": "Total pago: {amount}",
        "receipt.view": "Veja seu pedido e quando cada cartão for aberto",
        "receipt.view_text": "Seu pedido: {url}",
        "reply.subject": "{name} respondeu ao seu cartão 💌",
        "reply.about": "Sobre “{title}”:",
        "reply.see_all": "Ver todos os seus cartões enviados",
        "reply.see_all_text": "Seus cartões: {url}",
    },
    Language.EL_GR: {
        "kind.CHRISTMAS": "χριστουγεννιάτικη κάρτα",
        "kind.NEW_YEAR": "πρωτοχρονιάτικη κάρτα",
        "card.subject": "Έλαβες μια {kind} από {sender} {emoji}",
        "card.dear": "Για {name},",
        "card.sent_you": "Έλαβες μια κινούμενη τρισδιάστατη {kind} από {sender}.",
        "card.note_from": "Ένα σημείωμα από {sender}:",
        "card.open": "Άνοιξε την κάρτα σου",
        "card.open_text": "Άνοιξε την κάρτα σου: {url}",
        "card.opt_out": "Δεν θέλεις κάρτες από {sender};",
        "card.opt_out_text": "Δεν θέλεις τέτοιες κάρτες; {url}",
        "footer.sent_with": "Στάλθηκε με το eCards",
        "receipt.subject": "Η παραγγελία σου στο eCards: {title}",
        "receipt.thanks": "Ευχαριστούμε, {name}!",
        "receipt.paid": "Η κάρτα σου {title} πληρώθηκε και {when}.",
        "receipt.now": "είναι ήδη καθ’ οδόν",
        "receipt.later": "θα παραδοθεί στις {date}, ώρα {time} (UTC)",
        "receipt.recipients": "Παραλήπτες ({count}):",
        "receipt.total": "Σύνολο: {amount}",
        "receipt.view": "Δες την παραγγελία σου και πότε ανοίγει κάθε κάρτα",
        "receipt.view_text": "Η παραγγελία σου: {url}",
        "reply.subject": "Νέα απάντηση από {name} στην κάρτα σου 💌",
        "reply.about": "Για την κάρτα «{title}»:",
        "reply.see_all": "Δες όλες τις κάρτες που έστειλες",
        "reply.see_all_text": "Οι κάρτες σου: {url}",
    },
}

MONTHS: dict[Language, list[str]] = {
    Language.EN_GB: ["January", "February", "March", "April", "May", "June", "July", "August",
                     "September", "October", "November", "December"],
    Language.PT_BR: ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                     "setembro", "outubro", "novembro", "dezembro"],
    # Greek dates use the genitive: "25 Δεκεμβρίου".
    Language.EL_GR: ["Ιανουαρίου", "Φεβρουαρίου", "Μαρτίου", "Απριλίου", "Μαΐου", "Ιουνίου", "Ιουλίου",
                     "Αυγούστου", "Σεπτεμβρίου", "Οκτωβρίου", "Νοεμβρίου", "Δεκεμβρίου"],
}


def t(language: Language, key: str, **values: object) -> str:
    """The sentence `key` in `language` (English if missing), with `values` filled in."""
    template = TEXT.get(language, {}).get(key) or TEXT[Language.EN_GB][key]
    return template.format(**values)


def format_money(language: Language, amount_minor: int, currency: Currency) -> str:
    """£2.49 · € 2,49 · 2,49 € (as the site shows it, in the card's language)."""
    symbol = CURRENCY_SYMBOLS[currency]
    amount = f"{from_minor(amount_minor):.2f}"
    if language is Language.PT_BR:
        return f"{symbol} {amount.replace('.', ',')}"
    if language is Language.EL_GR:
        return f"{amount.replace('.', ',')} {symbol}"
    return f"{symbol}{amount}"


def format_date(language: Language, moment: datetime) -> str:
    """25 December 2026 · 25 de dezembro de 2026 · 25 Δεκεμβρίου 2026."""
    month = MONTHS[language][moment.month - 1]
    if language is Language.PT_BR:
        return f"{moment.day} de {month} de {moment.year}"
    return f"{moment.day} {month} {moment.year}"
