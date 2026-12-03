from enum import Enum


class Channel(str, Enum):
    TELEGRAM = "TELEGRAM"
    DISCORD = "DISCORD"
    SLACK = "SLACK"
    NTFY = "NTFY"
    EMAIL = "EMAIL"


class Priority(str, Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"


class DeliveryStatus(str, Enum):
    SENT = "SENT"
    FAILED = "FAILED"


class NotificationStatus(str, Enum):
    SENT = "SENT"              # every channel took it
    PARTIAL = "PARTIAL"        # some channels failed
    FAILED = "FAILED"          # every channel failed
    SUPPRESSED = "SUPPRESSED"  # a duplicate of a recent notification (dedupe_key)
