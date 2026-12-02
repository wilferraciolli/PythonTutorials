import logging

from starlette.requests import HTTPConnection
from workers import asgi

from main import app
from drops.factory import build_drop_service

logger = logging.getLogger(__name__)

# The HTTP side: the same FastAPI app as under uvicorn.
Base = asgi.entrypoint(app)


class Default(Base):
    """Adds the Cron Trigger (hourly): the same DropService.run() as POST /api/drops/runs, deleting finished drops."""

    async def scheduled(self, controller, *args):
        connection = HTTPConnection({"type": "http", "headers": [], "env": self.env})
        result = await build_drop_service(connection).run()
        logger.info("cron run: %s", result.model_dump())
