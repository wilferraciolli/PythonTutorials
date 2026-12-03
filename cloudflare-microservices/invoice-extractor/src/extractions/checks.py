"""
Arithmetic checks on extracted money fields. An LLM reads numbers well but
can misplace one; these checks don't change anything, they report what
doesn't add up, so a person (or the calling app) knows what to review.
"""
from typing import Optional

from extractions.fields import Fields, LineItem

# Rounding on printed documents: a cent per line adds up.
TOLERANCE = 0.02


def _close(a: float, b: float, lines: int = 1) -> bool:
    return abs(a - b) <= TOLERANCE * max(lines, 1)


def money_issues(fields: Fields) -> list[str]:
    issues: list[str] = []
    items: list[LineItem] = getattr(fields, "line_items", []) or []
    subtotal: Optional[float] = getattr(fields, "subtotal", None)
    tax: Optional[float] = getattr(fields, "tax", None)
    tip: Optional[float] = getattr(fields, "tip", None)
    total: Optional[float] = getattr(fields, "total", None)

    for index, item in enumerate(items, start=1):
        if None not in (item.quantity, item.unit_price, item.amount) \
                and not _close(item.quantity * item.unit_price, item.amount):
            issues.append(f"Line {index}: {item.quantity} x {item.unit_price} is not {item.amount}.")

    amounts = [item.amount for item in items if item.amount is not None]
    if amounts and len(amounts) == len(items):
        lines_sum = round(sum(amounts), 2)
        if subtotal is not None and not _close(lines_sum, subtotal, len(items)):
            issues.append(f"Line items add up to {lines_sum}, but the subtotal is {subtotal}.")
        elif subtotal is None and total is not None and tax is None and not _close(lines_sum, total, len(items)):
            issues.append(f"Line items add up to {lines_sum}, but the total is {total}.")

    if None not in (subtotal, total):
        expected = round(subtotal + (tax or 0) + (tip or 0), 2)
        # Prices that include tax (common for GST/VAT receipts) total the subtotal itself.
        if not _close(expected, total) and not _close(subtotal, total):
            issues.append(f"Subtotal {subtotal} + tax {tax or 0}" + (f" + tip {tip}" if tip else "")
                          + f" is {expected}, but the total is {total}.")
    return issues
