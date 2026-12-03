import logging

from starlette.requests import HTTPConnection
from workers import asgi

from main import app
from monitors.factory import build_monitor_service

logger = logging.getLogger(__name__)

# The HTTP side: the same FastAPI app as under uvicorn.
Base = asgi.entrypoint(app)


class Default(Base):
    """
    Adds the Cron Trigger (wrangler.jsonc "triggers": {"crons": ["* * * * *"]}).
    It runs the same MonitorService.run() as POST /api/runs. A cron has no
    request, so get_config and get_database get a scope holding the Worker env.
    """

    async def scheduled(self, controller, *args):
        connection = HTTPConnection({"type": "http", "headers": [], "env": self.env})
        result = await build_monitor_service(connection).run()
        logger.info("cron run: %s", result.model_dump())
