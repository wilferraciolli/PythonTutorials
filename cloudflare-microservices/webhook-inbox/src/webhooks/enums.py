from enum import Enum


class Verification(str, Enum):
    NONE = "NONE"
    HMAC_SHA256 = "HMAC_SHA256"  # generic hex HMAC of the body in a header you name
    GITHUB = "GITHUB"            # X-Hub-Signature-256
    STRIPE = "STRIPE"            # Stripe-Signature, with timestamp tolerance
    SVIX = "SVIX"                # svix-* headers: Clerk, Resend and others


class ForwardStatus(str, Enum):
    NONE = "NONE"           # the inbox doesn't relay
    PENDING = "PENDING"     # waiting for a (re)try
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"       # the last attempt failed; another is scheduled
    GAVE_UP = "GAVE_UP"     # out of attempts; replay by hand
    REJECTED = "REJECTED"   # bad signature: never relayed


class BodyEncoding(str, Enum):
    UTF8 = "UTF8"
    BASE64 = "BASE64"
