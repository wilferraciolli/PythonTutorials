from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from monitors import monitor_router
from pings import ping_router

app = FastAPI(
    title="Uptime Monitor",
    description="Checks URLs on a schedule and heartbeats from cron jobs, records status and latency, "
                "and alerts through the Notification Hub when something goes down or comes back.",
    version="0.1.0")

register_error_handlers(app)

# The status page is public and read-only; anything else needs an X-Api-Key.
app.add_middleware(EnvCORSMiddleware, default_origins="*")

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(monitor_router.router, prefix=API_PREFIX)
app.include_router(ping_router.router)
