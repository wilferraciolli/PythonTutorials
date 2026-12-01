from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from transcriptions import transcription_router

app = FastAPI(
    title="Speech to Text",
    description="Audio in, transcript with timestamps out (JSON, WebVTT, SRT or text). "
                "Groq Whisper first, Workers AI Whisper as fallback.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(transcription_router.router, prefix=API_PREFIX)
