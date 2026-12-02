import logging

from starlette.requests import HTTPConnection
from workers import asgi

from main import app
from renders.factory import build_render_service

logger = logging.getLogger(__name__)

# The HTTP side: the same FastAPI app as under uvicorn.
Base = asgi.entrypoint(app)


class Default(Base):
    """Adds the Cron Trigger (hourly): the same RenderService.run() as POST /api/renders/runs, deleting expired files."""

    async def scheduled(self, controller, *args):
        connection = HTTPConnection({"type": "http", "headers": [], "env": self.env})
        result = await build_render_service(connection).run()
        logger.info("cron run: %s", result.model_dump())
