from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from feeds import feed_router

app = FastAPI(
    title="Feed to JSON",
    description="Any RSS, Atom or JSON Feed (or a site's URL) as normalised JSON, merged and filtered.",
    version="0.1.0")

register_error_handlers(app)

# Called with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(feed_router.router, prefix=API_PREFIX)
