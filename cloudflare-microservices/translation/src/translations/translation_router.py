from fastapi import APIRouter, Depends, Request
from wiltech_labs_ai import get_ai, get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import get_database

from translations.engines import LlmEngine, M2m100Engine
from translations.schemas import EngineName, I18nRequest, I18nResponse, TranslationRequest, TranslationResponse
from translations.translation_service import TranslationCache, TranslationService

DEFAULT_PROVIDERS = ("groq", "cloudflare")

router = APIRouter(prefix="/translations", tags=["translations"],
                   dependencies=[Depends(require_api_key("text:translate"))])


def get_translation_service(request: Request) -> TranslationService:
    # Factories: a provider is only configured when a request actually uses that engine.
    engines = {
        EngineName.LLM: LlmEngine(lambda: get_fallback_ai(request, DEFAULT_PROVIDERS)),
        EngineName.M2M100: M2m100Engine(lambda: get_ai(request, "cloudflare")),
    }
    return TranslationService(engines, TranslationCache(get_database(request)))


@router.post("")
async def translate(body: TranslationRequest,
                    service: TranslationService = Depends(get_translation_service)) -> TranslationResponse:
    """One string or a list, translated in order. Placeholders like {name} and %s are kept."""
    return service.build_response("translation", TranslationResponse, await service.translate(body))


@router.post("/i18n")
async def translate_i18n(body: I18nRequest,
                         service: TranslationService = Depends(get_translation_service)) -> I18nResponse:
    """A whole i18n JSON file (nested objects of strings), returned with the same structure."""
    return service.build_response("i18n", I18nResponse, await service.translate_i18n(body))
