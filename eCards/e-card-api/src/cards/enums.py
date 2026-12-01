from enum import Enum


class CardStatus(str, Enum):
    DRAFT = "DRAFT"      # still being designed; editable
    ORDERED = "ORDERED"  # paid for; locked so every recipient sees what was bought


class CardFont(str, Enum):
    CLASSIC = "classic"
    SCRIPT = "script"
    MODERN = "modern"
    PLAYFUL = "playful"
