from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from translations import translation_router

app = FastAPI(
    title="Translation",
    description="Text, batches and i18n JSON files translated with placeholders kept intact. "
                "Groq first, Workers AI as fallback; Workers AI m2m100 for literal translation.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(translation_router.router, prefix=API_PREFIX)
