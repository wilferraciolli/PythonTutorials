from enum import Enum


class Device(str, Enum):
    """A coarse device class read from the User-Agent header."""
    DESKTOP = "DESKTOP"
    MOBILE = "MOBILE"
    TABLET = "TABLET"
    BOT = "BOT"
    UNKNOWN = "UNKNOWN"
