from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from drops import drop_router

app = FastAPI(
    title="File Drop",
    description="Upload a file or paste text and get an expiring share link, "
                "with an optional password, download limit and burn after reading.",
    version="0.1.0")

register_error_handlers(app)

# Creating drops needs an X-Api-Key; share links are opened directly, not through CORS.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(drop_router.api, prefix=API_PREFIX)
app.include_router(drop_router.share)
