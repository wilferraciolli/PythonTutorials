from wiltech_labs_core import AppError, ConflictError


class LinkExpiredError(AppError):
    """The short link exists but its expiry date has passed."""
    status_code = 410


class CodeTakenError(ConflictError):  # 409
    """A custom code is already used by another link."""
