from enum import Enum


class Language(str, Enum):
    """The languages eCards speaks. A card is written in one; its emails and its recipient page follow it."""
    EN_GB = "en-GB"
    PT_BR = "pt-BR"
    EL_GR = "el-GR"


DEFAULT_LANGUAGE = Language.EN_GB


def language_or_default(value: str | None) -> Language:
    """A stored or requested language, falling back to English for anything unknown."""
    try:
        return Language(value) if value else DEFAULT_LANGUAGE
    except ValueError:
        return DEFAULT_LANGUAGE
