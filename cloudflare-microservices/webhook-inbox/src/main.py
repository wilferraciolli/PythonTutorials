from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from webhooks import webhook_router

app = FastAPI(
    title="Webhook Inbox & Relay",
    description="Unique URLs that capture any webhook, verify its signature, keep it for inspection and replay, "
                "and relay it to your app with retries.",
    version="0.1.0")

register_error_handlers(app)

# Managed server to server with an X-Api-Key; providers don't use CORS.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(webhook_router.api, prefix=API_PREFIX)
app.include_router(webhook_router.capture)
