from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from extractions import extraction_router

app = FastAPI(
    title="Invoice Extractor",
    description="Invoices, receipts and business cards to validated JSON: the OCR service reads the file, "
                "Groq (or Workers AI) fills the fields, Python checks the sums.",
    version="0.1.0")

register_error_handlers(app)

# Called server to server with an X-Api-Key, so no browser origin by default.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(extraction_router.router, prefix=API_PREFIX)
