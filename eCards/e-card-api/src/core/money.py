from decimal import Decimal
from enum import Enum

from wiltech_labs_rest import money


class Currency(str, Enum):
    """Currencies a card can be bought in. Amounts are stored in minor units."""
    GBP = "GBP"
    EUR = "EUR"


CURRENCY_SYMBOLS = {Currency.GBP: "£", Currency.EUR: "€"}


def from_minor(amount_minor: int) -> Decimal:
    """2499 -> Decimal('24.99')."""
    return money(Decimal(amount_minor) / 100)


def format_amount(amount_minor: int, currency: Currency) -> str:
    """2499, GBP -> '£24.99' (for emails; the UI formats with Intl)."""
    return f"{CURRENCY_SYMBOLS[currency]}{from_minor(amount_minor):.2f}"
