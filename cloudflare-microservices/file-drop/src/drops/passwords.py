"""
Drop passwords: PBKDF2-SHA256 with a random salt. The share token is already
a 192-bit secret, so the password is a second factor for a short-lived link,
and the iteration count is kept modest for a Worker's CPU budget. Raise
PASSWORD_ITERATIONS on a paid plan or a server.
"""
import hashlib
import hmac
import secrets

DEFAULT_ITERATIONS = 20_000


def hash_password(password: str, iterations: int = DEFAULT_ITERATIONS) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), iterations).hex()
    return f"pbkdf2_sha256${iterations}${salt}${digest}"


def check_password(password: str, stored: str) -> bool:
    try:
        scheme, iterations, salt, digest = stored.split("$")
        if scheme != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations)).hex()
    except ValueError:
        return False
    return hmac.compare_digest(candidate, digest)
