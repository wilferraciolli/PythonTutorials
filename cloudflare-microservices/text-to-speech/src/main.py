from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from speech import speech_router

app = FastAPI(
    title="Text to Speech",
    description="Text in, MP3 out: Workers AI Deepgram Aura (English, Spanish) or any OpenAI-compatible "
                "speech server (e.g. Piper at home). Stored and cached by content.",
    version="0.1.0")

register_error_handlers(app)

# Audio links are used directly in <audio> tags, which don't need CORS; the API needs an X-Api-Key.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(speech_router.api, prefix=API_PREFIX)
app.include_router(speech_router.audio)
