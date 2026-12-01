from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config


def ui_base_url(connection: HTTPConnection) -> str:
    """Where the Angular app is served: card links in emails and Stripe redirects point here."""
    return (get_config(connection, "UI_BASE_URL", "http://localhost:4200") or "").rstrip("/")


def api_base_url(connection: HTTPConnection) -> str:
    """This API's public origin: image URLs inside emails must be absolute."""
    return (get_config(connection, "API_BASE_URL", "http://localhost:8001") or "").rstrip("/")
