from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from renders import render_router

app = FastAPI(
    title="HTML to PDF & Screenshot",
    description="A URL or HTML rendered by a real browser into a PDF or an image: Cloudflare Browser Rendering, "
                "or Gotenberg at home. Stored behind an expiring link.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(render_router.api, prefix=API_PREFIX)
app.include_router(render_router.files)
