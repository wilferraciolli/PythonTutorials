from fastapi import APIRouter, Depends, Request
from wiltech_labs_ai import get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import get_config, get_database

from text.analysis_cache_repository import AnalysisCacheRepository
from text.constants import (
    CLASSIFICATION_DATA_NAME,
    DEFAULT_PROVIDERS,
    ENTITIES_DATA_NAME,
    KEYWORDS_DATA_NAME,
    REDACTION_DATA_NAME,
    SCOPE_ANALYSE,
    SENTIMENT_DATA_NAME,
    SUMMARY_DATA_NAME,
)
from text.schemas import (
    ClassificationRequest,
    ClassificationResponse,
    EntitiesRequest,
    EntitiesResponse,
    KeywordsRequest,
    KeywordsResponse,
    RedactionRequest,
    RedactionResponse,
    SentimentRequest,
    SentimentResponse,
    SummaryRequest,
    SummaryResponse,
)
from text.text_service import TextService

# Every call can spend free-tier LLM quota, so every route needs an API key.
router = APIRouter(tags=["text"], dependencies=[Depends(require_api_key(SCOPE_ANALYSE))])


def get_text_service(request: Request) -> TextService:
    return TextService(
        ai_factory=lambda: get_fallback_ai(request, DEFAULT_PROVIDERS),
        cache=AnalysisCacheRepository(get_database(request)),
        cache_enabled=(get_config(request, "ANALYSIS_CACHE", "on") or "on").lower() != "off",
    )


@router.post("/summaries")
async def summarise(body: SummaryRequest, service: TextService = Depends(get_text_service)) -> SummaryResponse:
    """A one-line TL;DR, a paragraph, or bullet points."""
    return service.build_response(SummaryResponse, SUMMARY_DATA_NAME, await service.summarise(body))


@router.post("/sentiments")
async def sentiment(body: SentimentRequest, service: TextService = Depends(get_text_service)) -> SentimentResponse:
    """POSITIVE / NEUTRAL / NEGATIVE / MIXED with a score from -1 to 1."""
    return service.build_response(SentimentResponse, SENTIMENT_DATA_NAME, await service.sentiment(body))


@router.post("/classifications")
async def classify(
        body: ClassificationRequest, service: TextService = Depends(get_text_service)) -> ClassificationResponse:
    """Picks from the labels you pass (only those labels)."""
    return service.build_response(ClassificationResponse, CLASSIFICATION_DATA_NAME, await service.classify(body))


@router.post("/redactions")
async def redact(body: RedactionRequest, service: TextService = Depends(get_text_service)) -> RedactionResponse:
    """Masks personal data: regex for e-mails, phones, cards, IBANs, IPs; the LLM for names, addresses, IDs."""
    return service.build_response(RedactionResponse, REDACTION_DATA_NAME, await service.redact(body))


@router.post("/entities")
async def entities(body: EntitiesRequest, service: TextService = Depends(get_text_service)) -> EntitiesResponse:
    """People, organisations, places, dates, amounts, products and events named in the text."""
    return service.build_response(EntitiesResponse, ENTITIES_DATA_NAME, await service.extract_entities(body))


@router.post("/keywords")
async def keywords(body: KeywordsRequest, service: TextService = Depends(get_text_service)) -> KeywordsResponse:
    """Keywords and key phrases, most important first."""
    return service.build_response(KeywordsResponse, KEYWORDS_DATA_NAME, await service.keywords(body))
