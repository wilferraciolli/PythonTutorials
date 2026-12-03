import logging

from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config

from ocr.enums import OcrProvider
from ocr.providers.base import OcrBackend
from ocr.providers.gemini import GeminiOcr
from ocr.providers.groq_vision import GroqVisionOcr
from ocr.providers.ocrspace import OcrSpaceOcr

logger = logging.getLogger(__name__)

DEFAULT_ORDER = "GROQ,GEMINI,OCRSPACE"
DEFAULT_GROQ_VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


def provider_order(request: HTTPConnection) -> list[OcrProvider]:
    """OCR_PROVIDERS, e.g. "GEMINI,OCRSPACE"; unknown names are a startup-time mistake, so they raise."""
    raw = get_config(request, "OCR_PROVIDERS") or DEFAULT_ORDER
    return [OcrProvider(name.strip().upper()) for name in raw.split(",") if name.strip()]


def get_ocr_backends(request: HTTPConnection) -> list[OcrBackend]:
    """The configured backends in OCR_PROVIDERS order. One without its key is skipped."""
    backends: list[OcrBackend] = []
    for provider in provider_order(request):
        if provider == OcrProvider.GROQ:
            key = get_config(request, "GROQ_API_KEY")
            if key:
                backends.append(GroqVisionOcr(
                    key,
                    get_config(request, "GROQ_BASE_URL") or "https://api.groq.com/openai/v1",
                    get_config(request, "GROQ_VISION_MODEL") or DEFAULT_GROQ_VISION_MODEL))
        elif provider == OcrProvider.GEMINI:
            key = get_config(request, "GEMINI_API_KEY")
            if key:
                backends.append(GeminiOcr(key, get_config(request, "GEMINI_MODEL") or DEFAULT_GEMINI_MODEL))
        elif provider == OcrProvider.OCRSPACE:
            key = get_config(request, "OCRSPACE_API_KEY")
            if key:
                backends.append(OcrSpaceOcr(key))
    return backends
