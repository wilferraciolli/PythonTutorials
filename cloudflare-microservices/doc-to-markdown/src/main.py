from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from conversions import conversion_router

app = FastAPI(
    title="Doc to Markdown",
    description="PDF, Office, HTML, CSV and images in, Markdown out. Cloudflare Workers AI toMarkdown, "
                "with a pure-Python converter for text formats.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(conversion_router.router, prefix=API_PREFIX)
