from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_config, get_database

from images.image_service import AnalysisCache, ImageService
from images.providers import GeminiVision, GroqVision, Image, VisionBackend
from images.schemas import ImageAnalysisResponse

router = APIRouter(prefix="/image-analyses", tags=["image analysis"],
                   dependencies=[Depends(require_api_key("images:analyse"))])

MAX_UPLOAD_BYTES = 14 * 1024 * 1024
_BY_EXTENSION = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif"}


def get_backends(request: Request) -> list[VisionBackend]:
    """IMAGE_PROVIDERS order (default GROQ,GEMINI); a provider without its key is skipped."""
    backends: list[VisionBackend] = []
    for name in (get_config(request, "IMAGE_PROVIDERS") or "GROQ,GEMINI").upper().split(","):
        name = name.strip()
        if name == "GROQ" and get_config(request, "GROQ_API_KEY"):
            backends.append(GroqVision(get_config(request, "GROQ_API_KEY"),
                                       get_config(request, "GROQ_BASE_URL") or "https://api.groq.com/openai/v1",
                                       get_config(request, "GROQ_VISION_MODEL")
                                       or "meta-llama/llama-4-scout-17b-16e-instruct"))
        elif name == "GEMINI" and get_config(request, "GEMINI_API_KEY"):
            backends.append(GeminiVision(get_config(request, "GEMINI_API_KEY"),
                                         get_config(request, "GEMINI_MODEL") or "gemini-2.5-flash"))
    return backends


def get_image_service(request: Request) -> ImageService:
    return ImageService(get_backends(request), AnalysisCache(get_database(request)))


@router.post("")
async def analyse_image(
        file: Annotated[UploadFile, File(description="PNG, JPEG, WebP or GIF")],
        language: Annotated[str, Form(pattern=r"^[a-z]{2}(-[A-Z]{2})?$")] = "en",
        service: ImageService = Depends(get_image_service),
) -> ImageAnalysisResponse:
    """Caption, alt text, tags, objects, any text in the image, and a safe-for-work flag."""
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content or len(content) > MAX_UPLOAD_BYTES:
        raise InvalidInputError("Send an image between 1 byte and 14 MB.")
    name = file.filename or "image"
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    mime_type = _BY_EXTENSION.get(extension) or file.content_type or "application/octet-stream"
    return service.build_response(await service.analyse(Image(name, mime_type, content), language))
