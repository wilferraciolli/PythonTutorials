"""
CV dates are partial: "2019", "Mar 2021", "março de 2021", "03/2021",
"2021-03". They are kept as "YYYY-MM" or "YYYY" strings and never padded out
to a full date the CV doesn't give.
"""
import re
import unicodedata
from typing import Optional

PRESENT_WORDS = {
    "present", "current", "currently", "now", "today", "ongoing", "to date", "till date", "date",
    "atual", "atualmente", "presente", "hoje", "o momento", "momento",      # pt
    "actualidad", "actualmente", "actual", "hoy",                            # es
    "σημερα", "τωρα",                                                       # el (accents stripped)
    "heute", "aujourd'hui", "oggi", "in corso",                             # de, fr, it
}

# First letters of month names (accents stripped, lower case) in en, pt, es, fr, de, it and el.
# Greek June/July share three letters, so they use four.
MONTH_PREFIXES = {
    "ιουν": 6, "ιουλ": 7,
    "jan": 1, "ene": 1, "gen": 1, "jän": 1, "jan.": 1, "ιαν": 1,
    "feb": 2, "fev": 2, "fév": 2, "φεβ": 2,
    "mar": 3, "mär": 3, "μαρ": 3,
    "apr": 4, "abr": 4, "avr": 4, "απρ": 4,
    "may": 5, "mai": 5, "mag": 5, "μαι": 5,
    "jun": 6, "jui": 6, "giu": 6,
    "jul": 7, "lug": 7,
    "aug": 8, "ago": 8, "aoû": 8, "aou": 8, "αυγ": 8,
    "sep": 9, "set": 9, "σεπ": 9,
    "oct": 10, "out": 10, "okt": 10, "ott": 10, "οκτ": 10,
    "nov": 11, "νοε": 11, "νοεμ": 11,
    "dec": 12, "dez": 12, "dic": 12, "déc": 12, "δεκ": 12,
}

YEAR = r"((?:19|20)\d{2})"


def _plain(value: str) -> str:
    """Lower case without accents: 'Março' -> 'marco', 'Σήμερα' -> 'σημερα'."""
    decomposed = unicodedata.normalize("NFD", value.strip().lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def is_present(value) -> bool:
    return isinstance(value, str) and _plain(value).strip(" .") in PRESENT_WORDS


def _month_from_name(name: str) -> Optional[int]:
    plain = _plain(name).rstrip(".")
    # French "juin"/"juillet" both start "jui"
    if plain.startswith("juil"):
        return 7
    for length in (4, 3):
        month = MONTH_PREFIXES.get(plain[:length])
        if month:
            return month
    return None


def _format(year: int, month: Optional[int]) -> str:
    if month is not None and not 1 <= month <= 12:
        raise ValueError(f"month {month} is not 1-12")
    return f"{year:04d}" if month is None else f"{year:04d}-{month:02d}"


def partial_date(value) -> Optional[str]:
    """'Mar 2021' -> '2021-03', '2019' -> '2019', blank -> None. Anything else raises ValueError."""
    if value is None:
        return None
    if isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        raise ValueError(f"{value!r} is not a date")
    text = value.strip()
    if not text:
        return None

    if match := re.fullmatch(YEAR, text):
        return _format(int(match[1]), None)
    if match := re.fullmatch(YEAR + r"[-/.](\d{1,2})(?:[-/.]\d{1,2})?", text):        # 2021-03(-15)
        return _format(int(match[1]), int(match[2]))
    if match := re.fullmatch(r"(\d{1,2})[-/.]" + YEAR, text):                          # 03/2021
        return _format(int(match[2]), int(match[1]))
    if match := re.fullmatch(r"(\d{1,2})[-/.](\d{1,2})[-/.]" + YEAR, text):            # 15/03/2021
        first, second = int(match[1]), int(match[2])
        return _format(int(match[3]), second if second <= 12 else first)
    if match := re.fullmatch(r"([^\W\d_]+)\.?(?:\s+de)?,?\s+" + YEAR, text):          # Mar 2021, março de 2021
        month = _month_from_name(match[1])
        if month:
            return _format(int(match[2]), month)
    raise ValueError(f"{value!r} is not a date like YYYY-MM or YYYY")


def month_index(value: str, end: bool) -> int:
    """'2021-03' -> a month count. A bare year is January as a start and December as an end."""
    year, _, month = value.partition("-")
    return int(year) * 12 + (int(month) - 1 if month else (11 if end else 0))
