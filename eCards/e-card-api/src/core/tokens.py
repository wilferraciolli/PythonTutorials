import hashlib
import secrets


def new_token() -> str:
    """An unguessable URL-safe token (256 bits) for recipient card links."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Guest tokens are never stored as-is, only their SHA-256."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
