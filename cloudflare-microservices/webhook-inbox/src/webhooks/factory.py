from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config, get_database

from webhooks.forwarder import Forwarder
from webhooks.webhook_repository import WebhookRepository
from webhooks.webhook_service import WebhookService


def build_webhook_service(connection: HTTPConnection, fallback_base_url: str = "") -> WebhookService:
    """Shared by the HTTP routes and the Worker's cron handler (which only has the env)."""
    base_url = get_config(connection, "PUBLIC_BASE_URL") or fallback_base_url
    return WebhookService(WebhookRepository(get_database(connection)), Forwarder(), base_url)
