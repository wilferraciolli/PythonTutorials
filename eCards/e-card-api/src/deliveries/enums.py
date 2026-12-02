from enum import Enum


class DeliveryStatus(str, Enum):
    PENDING_PAYMENT = "PENDING_PAYMENT"  # order not paid yet
    SCHEDULED = "SCHEDULED"              # paid; goes out at scheduled_at
    SENDING = "SENDING"                  # claimed by a dispatcher run
    SENT = "SENT"                        # email handed to the provider
    FAILED = "FAILED"                    # gave up after MAX_ATTEMPTS
    CANCELLED = "CANCELLED"              # cancelled by the sender/admin, or the order was never paid
    REVOKED = "REVOKED"                  # sent, then the sender switched the link off
    BLOCKED = "BLOCKED"                  # not sent: the recipient asked not to get cards
    EXPIRED = "EXPIRED"                  # sent long ago; the card's content has been cleared
