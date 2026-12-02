import logging

from starlette.requests import HTTPConnection
from workers import asgi

from main import app
from webhooks.factory import build_webhook_service

logger = logging.getLogger(__name__)

Base = asgi.entrypoint(app)


class Default(Base):
    """Adds the Cron Trigger: the same WebhookService.run() as POST /api/runs, retrying due relays."""

    async def scheduled(self, controller, *args):
        connection = HTTPConnection({"type": "http", "headers": [], "env": self.env})
        result = await build_webhook_service(connection).run()
        logger.info("cron run: %s", result.model_dump())
