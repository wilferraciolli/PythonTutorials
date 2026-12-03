from enum import Enum


class DocumentKind(str, Enum):
    INVOICE = "INVOICE"
    RECEIPT = "RECEIPT"
    BUSINESS_CARD = "BUSINESS_CARD"
    CUSTOM = "CUSTOM"  # the caller names the fields
