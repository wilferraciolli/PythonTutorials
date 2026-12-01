from dataclasses import dataclass, field
from typing import Any


@dataclass
class BackgroundConnection:
    """
    Stands in for a request outside one (the local dispatch loop): the
    wiltech-labs-core factories (`get_database`, `get_email_sender`, ...)
    only read `connection.scope.get("env")`, so an empty scope falls back to
    the process environment / .env, exactly like a uvicorn request.
    """
    scope: dict[str, Any] = field(default_factory=dict)
