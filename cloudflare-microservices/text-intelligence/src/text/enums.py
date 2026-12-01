from enum import Enum


class Operation(str, Enum):
    """What was asked for; part of the cache key."""
    SUMMARY = "SUMMARY"
    SENTIMENT = "SENTIMENT"
    CLASSIFICATION = "CLASSIFICATION"
    REDACTION = "REDACTION"
    ENTITIES = "ENTITIES"
    KEYWORDS = "KEYWORDS"


class SummaryStyle(str, Enum):
    TLDR = "TLDR"            # one sentence
    PARAGRAPH = "PARAGRAPH"  # up to max_words
    BULLETS = "BULLETS"      # a few short points


class Sentiment(str, Enum):
    POSITIVE = "POSITIVE"
    NEUTRAL = "NEUTRAL"
    NEGATIVE = "NEGATIVE"
    MIXED = "MIXED"


class EntityType(str, Enum):
    PERSON = "PERSON"
    ORGANISATION = "ORGANISATION"
    LOCATION = "LOCATION"
    DATE = "DATE"
    MONEY = "MONEY"
    PRODUCT = "PRODUCT"
    EVENT = "EVENT"
    OTHER = "OTHER"


class PiiType(str, Enum):
    # Found by regular expressions: exact, free and instant.
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    CREDIT_CARD = "CREDIT_CARD"
    IBAN = "IBAN"
    IP_ADDRESS = "IP_ADDRESS"
    # Found by the LLM: things a pattern can't recognise.
    PERSON = "PERSON"
    ADDRESS = "ADDRESS"
    ID_NUMBER = "ID_NUMBER"
    DATE_OF_BIRTH = "DATE_OF_BIRTH"


REGEX_PII_TYPES = frozenset({PiiType.EMAIL, PiiType.PHONE, PiiType.CREDIT_CARD, PiiType.IBAN, PiiType.IP_ADDRESS})
LLM_PII_TYPES = frozenset(PiiType) - REGEX_PII_TYPES
