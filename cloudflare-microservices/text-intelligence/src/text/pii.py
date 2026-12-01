"""
Personal data that has a fixed shape, found with regular expressions, plus the
helpers that turn any found text into non-overlapping spans and mask them.
"""
import ipaddress
import re
from dataclasses import dataclass
from typing import Iterable

from text.enums import PiiType

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
_CARD = re.compile(r"(?<![\d-])\d(?:[ -]?\d){12,18}(?![\d-])")
_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b")
# Not followed by another digit or ".digit" (1.2.3.4.5), but a full stop ending the sentence is fine.
_IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?!\d|\.\d)")
# Phone numbers: optional +, then digits with spaces, dots, dashes or brackets.
_PHONE = re.compile(r"(?<![\w+])\+?\(?\d[\d\s().-]{6,}\d(?!\w)")
_DOTTED_QUAD = re.compile(r"\d+(?:\.\d+){3}")


@dataclass(frozen=True)
class Span:
    type: PiiType
    start: int
    end: int


def _luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2:
            value = value * 2 - 9 if value > 4 else value * 2
        total += value
    return total % 10 == 0


def _iban_valid(candidate: str) -> bool:
    compact = candidate.replace(" ", "")
    if not 15 <= len(compact) <= 34:
        return False
    rearranged = compact[4:] + compact[:4]
    return int("".join(str(int(char, 36)) for char in rearranged)) % 97 == 1


def find_regex_pii(text: str) -> list[Span]:
    """Every e-mail, card (Luhn-checked), IBAN (checksum), IPv4 and phone number, possibly overlapping."""
    spans: list[Span] = []
    spans += [Span(PiiType.EMAIL, m.start(), m.end()) for m in _EMAIL.finditer(text)]
    spans += [
        Span(PiiType.CREDIT_CARD, m.start(), m.end())
        for m in _CARD.finditer(text) if _luhn(re.sub(r"\D", "", m.group()))
    ]
    spans += [Span(PiiType.IBAN, m.start(), m.end()) for m in _IBAN.finditer(text) if _iban_valid(m.group())]
    for m in _IPV4.finditer(text):
        try:
            ipaddress.IPv4Address(m.group())
        except ValueError:
            continue
        spans.append(Span(PiiType.IP_ADDRESS, m.start(), m.end()))
    spans += [Span(PiiType.PHONE, m.start(), m.end()) for m in _PHONE.finditer(text) if _looks_like_phone(m.group())]
    return spans


def _looks_like_phone(candidate: str) -> bool:
    if _DOTTED_QUAD.fullmatch(candidate):  # an IP address or a version number
        return False
    digits = len(re.sub(r"\D", "", candidate))
    # International (+64 21 555 0199) up to 15 digits (E.164); national
    # (021 555 0199, (555) 123-4567) up to 11, so long digit runs like
    # account or card fragments aren't taken for phone numbers.
    return 8 <= digits <= (15 if candidate.startswith("+") else 11)


def locate(text: str, found: str, pii_type: PiiType) -> list[Span]:
    """
    Every place `found` occurs in `text`. LLMs are told to copy text exactly,
    but their character offsets can't be trusted, so offsets are found here;
    something the model invented simply isn't found.
    """
    found = found.strip()
    if len(found) < 2:
        return []
    spans, start = [], text.find(found)
    while start != -1:
        spans.append(Span(pii_type, start, start + len(found)))
        start = text.find(found, start + len(found))
    return spans


def resolve_overlaps(spans: Iterable[Span]) -> list[Span]:
    """
    Keep spans that don't overlap, preferring the earliest and then the
    longest (a card number wins over the "phone number" inside it).
    """
    kept: list[Span] = []
    for span in sorted(spans, key=lambda s: (s.start, -(s.end - s.start))):
        if kept and span.start < kept[-1].end:
            continue
        kept.append(span)
    return kept


def mask(text: str, spans: list[Span]) -> str:
    """Replaces each span (non-overlapping, sorted) with `[TYPE]`."""
    parts, cursor = [], 0
    for span in spans:
        parts += [text[cursor:span.start], f"[{span.type.value}]"]
        cursor = span.end
    parts.append(text[cursor:])
    return "".join(parts)
