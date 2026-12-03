from fastapi import FastAPI
from wiltech_labs_core import EnvCORSMiddleware, database_check, health_router, register_error_handlers
from wiltech_labs_rest import API_PREFIX

from images import image_router

app = FastAPI(
    title="Image Toolkit",
    description="Store images once; serve resized and converted variants by URL (Cloudflare Images binding "
                "or imgproxy at home). EXIF stripping and dimensions in pure Python.",
    version="0.1.0")

register_error_handlers(app)

# Images are used directly in <img> tags (no CORS needed); managing them needs an X-Api-Key.
app.add_middleware(EnvCORSMiddleware)

app.include_router(health_router({"db": database_check}), prefix=API_PREFIX)
app.include_router(image_router.api, prefix=API_PREFIX)
app.include_router(image_router.serve)
