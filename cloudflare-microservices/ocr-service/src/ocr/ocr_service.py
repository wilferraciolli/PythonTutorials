import hashlib
import json
import logging
from typing import Optional
from uuid import uuid4

from wiltech_labs_core import InvalidInputError, NotConfiguredError, TooManyRequestsError, UpstreamError
from wiltech_labs_rest import Message, MessageType, NoMetadata, utc_now

from ocr.constants import OCR_RESULT_DATA_NAME
from ocr.enums import OcrProvider
from ocr.models import OcrCacheModel
from ocr.ocr_cache_repository import OcrCacheRepository
from ocr.providers.base import OcrBackend, OcrInput, OcrOutput
from ocr.schemas import OcrPageDTO, OcrResultDTO, OcrResultResponse

logger = logging.getLogger(__name__)


class OcrService:
    """
    Tries the configured backends in order (OCR_PROVIDERS) that can read the
    file, moving on when one is rate-limited or fails, so the work spreads
    across several free tiers. Results are cached by file hash.
    """

    def __init__(self, backends: list[OcrBackend], cache: OcrCacheRepository) -> None:
        self.backends = backends
        self.cache = cache

    async def read(self, source: OcrInput, requested: Optional[OcrProvider]) -> tuple[OcrResultDTO, list[Message]]:
        digest = hashlib.sha256(source.content).hexdigest()
        cache_key = hashlib.sha256(f"{digest}:{source.language or ''}".encode()).hexdigest()

        hit = await self.cache.get(cache_key)
        if hit is not None and (requested is None or hit.provider == requested):
            pages = [OcrPageDTO(**page) for page in json.loads(hit.pages)]
            dto = self._dto(hit.result_id, source, digest, hit.provider, hit.model, pages, hit.created_date, True)
            return dto, [Message(type=MessageType.INFO, value="Served from cache.")]

        output, provider, failed = await self._read_with_fallback(source, requested)
        pages = [OcrPageDTO(page=page.page, text=page.text) for page in output.pages]
        dto = self._dto(str(uuid4()), source, digest, provider, output.model, pages, utc_now(), False)
        await self.cache.put(OcrCacheModel(
            cache_key=cache_key, result_id=dto.id, provider=provider, model=output.model,
            pages=json.dumps([page.model_dump() for page in pages]), created_date=dto.created_date))

        messages = []
        if failed:
            messages.append(Message(type=MessageType.INFO,
                                    value=f"Read by {provider.value}; {', '.join(p.value for p in failed)} "
                                          "failed or was rate-limited."))
        if not dto.full_text:
            messages.append(Message(type=MessageType.WARNING, value="No text was found in the file."))
        return dto, messages

    async def _read_with_fallback(
            self, source: OcrInput, requested: Optional[OcrProvider],
    ) -> tuple[OcrOutput, OcrProvider, list[OcrProvider]]:
        configured = [b for b in self.backends if requested is None or b.provider == requested]
        if not configured:
            raise NotConfiguredError(
                f"OCR provider {requested.value} isn't configured" if requested else
                "No OCR provider is configured: set GROQ_API_KEY, GEMINI_API_KEY or OCRSPACE_API_KEY")

        able = [backend for backend in configured if backend.supports(source)]
        if not able:
            names = ", ".join(b.provider.value for b in configured)
            raise InvalidInputError(
                f"None of the configured providers ({names}) can read this {source.mime_type} file of "
                f"{len(source.content) // 1024} KB. PDFs need GEMINI or OCRSPACE (1 MB on the free tier); "
                "GROQ reads images up to 4 MB.")

        failed: list[OcrProvider] = []
        rate_limited: list[TooManyRequestsError] = []
        for backend in able:
            try:
                return await backend.read(source), backend.provider, failed
            except TooManyRequestsError as exc:
                rate_limited.append(exc)
            except UpstreamError as exc:
                logger.warning("OCR provider %s failed: %s", backend.provider.value, exc.detail)
            failed.append(backend.provider)

        if len(rate_limited) == len(able):
            # Every provider is out of quota: tell the client when to come back.
            waits = [exc.retry_after for exc in rate_limited if exc.retry_after]
            raise TooManyRequestsError("Every OCR provider is rate-limited. Try again later.",
                                       retry_after=min(waits) if waits else 60)
        raise UpstreamError("The OCR providers are unavailable at the moment. Try again shortly.")

    @staticmethod
    def _dto(result_id, source: OcrInput, digest, provider, model, pages, created_date, cached) -> OcrResultDTO:
        return OcrResultDTO(
            id=result_id, name=source.name, mime_type=source.mime_type, size_bytes=len(source.content),
            sha256=digest, provider=provider, model=model, pages=pages,
            full_text="\n\n".join(page.text for page in pages if page.text).strip(),
            cached=cached, created_date=created_date,
        )

    @staticmethod
    def build_response(result: tuple[OcrResultDTO, list[Message]]) -> OcrResultResponse:
        dto, messages = result
        return OcrResultResponse.of(OCR_RESULT_DATA_NAME, dto, NoMetadata(), messages=messages)
