from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from text import text_router

app = FastAPI(
    title="Text Intelligence",
    description="Summaries, sentiment, classification, PII redaction, entities and keywords. "
                "Groq first, Workers AI as fallback.",
    version="0.1.0")

# AppError subclasses become `{"detail": ...}` with their status code:
# NotConfiguredError 503 (no provider set up), UpstreamError 502 (every provider failed).
register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(text_router.router, prefix=API_PREFIX)
