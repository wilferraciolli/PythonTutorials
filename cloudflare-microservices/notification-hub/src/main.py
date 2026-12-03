from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from notifications import notification_router

app = FastAPI(
    title="Notification Hub",
    description="One API to send a message to Telegram, Discord, Slack, ntfy and email, "
                "with a send history and de-duplication.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(notification_router.router, prefix=API_PREFIX)
