from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from links import link_router
from redirects import redirect_router

app = FastAPI(
    title="URL Shortener",
    description="Short links with click analytics. Apps manage links with an API key; anyone can follow them.",
    version="0.1.0")

# AppError subclasses (NotFoundError, CodeTakenError, LinkExpiredError, ...)
# become `{"detail": ...}` with their status code.
register_error_handlers(app)

# Links are managed by apps (server to server) with an X-Api-Key, so no
# browser origin is allowed by default. Set CORS_ORIGINS for a web dashboard.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(link_router.router, prefix=API_PREFIX)

# Last: `/{code}` would otherwise shadow any route added after it.
app.include_router(redirect_router.router)
