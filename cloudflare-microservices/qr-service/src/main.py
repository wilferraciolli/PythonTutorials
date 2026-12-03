from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from barcodes import barcode_router
from qr_codes import qr_code_router

app = FastAPI(
    title="QR Service",
    description="QR codes (text, Wi-Fi, vCard) and barcodes (EAN, UPC, Code 128, ...) as SVG or PNG.",
    version="0.1.0")

# AppError subclasses (InvalidInputError, ...) raised by services become
# `{"detail": ...}` with their status code.
register_error_handlers(app)

# The service is public and stateless (no cookies, no user data), so any site
# may call it by default. Set CORS_ORIGINS to restrict it.
app.add_middleware(EnvCORSMiddleware, default_origins="*")

app.include_router(health_router(), prefix=API_PREFIX)
app.include_router(qr_code_router.router, prefix=API_PREFIX)
app.include_router(barcode_router.router, prefix=API_PREFIX)
