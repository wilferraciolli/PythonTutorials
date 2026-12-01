from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "PENDING"      # waiting for payment
    PAID = "PAID"
    CANCELLED = "CANCELLED"  # checkout abandoned / expired
    REFUNDED = "REFUNDED"
