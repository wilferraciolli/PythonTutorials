from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from cvs import cv_router

app = FastAPI(
    title="CV Parser",
    description="CVs (DOCX, PDF, image or text) to structured JSON: contact details, experience, education, "
                "skills and languages, only as the CV states them, with redaction profiles and opt-in experience "
                "totals and document checks. "
                "Nothing is stored, and candidates are never scored.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(cv_router.router, prefix=API_PREFIX)
