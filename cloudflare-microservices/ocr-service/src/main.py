from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from ocr import ocr_router

app = FastAPI(
    title="OCR Service",
    description="PDF or image in, text out. Groq vision, Gemini and OCR.space, tried in order.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(ocr_router.router, prefix=API_PREFIX)
