from enum import Enum


class CardStatus(str, Enum):
    DRAFT = "DRAFT"      # still being designed; editable
    ORDERED = "ORDERED"  # paid for; locked so every recipient sees what was bought
    EXPIRED = "EXPIRED"  # bought long ago; its content was cleared (privacy.retention)


class MusicTrack(str, Enum):
    """Built-in background music: public-domain carols the UI plays as a music box."""
    JINGLE_BELLS = "jingle_bells"
    SILENT_NIGHT = "silent_night"
    WE_WISH_YOU = "we_wish_you"
    DECK_THE_HALLS = "deck_the_halls"
    JOY_TO_THE_WORLD = "joy_to_the_world"
    AULD_LANG_SYNE = "auld_lang_syne"


class CardFont(str, Enum):
    CLASSIC = "classic"
    SCRIPT = "script"
    MODERN = "modern"
    PLAYFUL = "playful"
