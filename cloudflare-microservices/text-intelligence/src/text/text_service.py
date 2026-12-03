import hashlib
import json
import logging
from typing import Awaitable, Callable, Optional, TypeVar

from pydantic import BaseModel, ValidationError
from wiltech_labs_ai import FallbackAI, FallbackReply
from wiltech_labs_core import UpstreamError
from wiltech_labs_rest import ApiResponse, Message, MessageType, NoMetadata, utc_now

from text import prompts
from text.analysis_cache_repository import AnalysisCacheRepository
from text.answers import (
    ClassificationAnswer,
    FoundTextAnswer,
    KeywordsAnswer,
    LlmAnswer,
    SentimentAnswer,
    SummaryAnswer,
)
from text.constants import JSON_ATTEMPTS, MAX_ANSWER_TOKENS
from text.enums import LLM_PII_TYPES, EntityType, Operation, PiiType, SummaryStyle
from text.pii import Span, find_regex_pii, locate, mask, resolve_overlaps
from text.schemas import (
    AnalysisDTO,
    ClassificationDTO,
    ClassificationRequest,
    EntitiesDTO,
    EntitiesRequest,
    EntityDTO,
    KeywordsDTO,
    KeywordsRequest,
    LabelScoreDTO,
    PiiMatchDTO,
    RedactionDTO,
    RedactionRequest,
    SentimentDTO,
    SentimentRequest,
    SummaryDTO,
    SummaryRequest,
)

logger = logging.getLogger(__name__)

A = TypeVar("A", bound=LlmAnswer)
R = TypeVar("R")
D = TypeVar("D", bound=AnalysisDTO)

Result = tuple[D, list[Message]]


def parse_json_object(text: str) -> dict:
    """The JSON object in a reply, tolerating ```json fences or a sentence around it."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("the reply contains no JSON object")
    value = json.loads(text[start:end + 1])
    if not isinstance(value, dict):
        raise ValueError("the reply is not a JSON object")
    return value


class TextService:
    """
    Small LLM tasks with validated JSON answers. Python does the glue: prompt,
    validate, retry once on a malformed answer, post-process (drop labels and
    entities the model invented), cache. The provider does the thinking.
    """

    def __init__(
            self,
            ai_factory: Callable[[], FallbackAI],
            cache: AnalysisCacheRepository,
            cache_enabled: bool = True,
    ) -> None:
        # A factory, so a regex-only redaction works with no AI provider configured.
        self._ai_factory = ai_factory
        self.cache = cache
        self.cache_enabled = cache_enabled

    # --- Operations ----------------------------------------------------------

    async def summarise(self, request: SummaryRequest) -> Result[SummaryDTO]:
        def convert(answer: SummaryAnswer) -> tuple[str, Optional[list[str]]]:
            if request.style == SummaryStyle.BULLETS:
                bullets = [bullet.strip() for bullet in answer.bullets if bullet.strip()]
                if not bullets:
                    raise ValueError('"bullets" must be a non-empty list')
                return "\n".join(f"- {bullet}" for bullet in bullets), bullets
            if not answer.summary.strip():
                raise ValueError('"summary" must not be empty')
            return answer.summary.strip(), None

        async def compute() -> Result[SummaryDTO]:
            (summary, bullets), reply = await self._ask(
                prompts.summary(request.style, request.max_words), request.text, SummaryAnswer, convert)
            dto = SummaryDTO(**self._source(reply), style=request.style, summary=summary, bullets=bullets)
            return dto, self._fallback_messages(reply)

        return await self._cached(Operation.SUMMARY, request, SummaryDTO, compute)

    async def sentiment(self, request: SentimentRequest) -> Result[SentimentDTO]:
        async def compute() -> Result[SentimentDTO]:
            answer, reply = await self._ask(prompts.sentiment(), request.text, SentimentAnswer, lambda a: a)
            dto = SentimentDTO(**self._source(reply), label=answer.label, score=round(answer.score, 3))
            return dto, self._fallback_messages(reply)

        return await self._cached(Operation.SENTIMENT, request, SentimentDTO, compute)

    async def classify(self, request: ClassificationRequest) -> Result[ClassificationDTO]:
        known = {label.lower(): label for label in request.labels}

        def convert(answer: ClassificationAnswer) -> list[LabelScoreDTO]:
            best: dict[str, float] = {}
            for item in answer.labels:
                label = known.get(item.label.strip().lower())
                if label is not None:  # a label we didn't offer is dropped
                    best[label] = max(best.get(label, 0.0), item.confidence)
            if not best:
                raise ValueError(f"no label from the list was chosen; use one of {request.labels}")
            ranked = sorted(best.items(), key=lambda pair: pair[1], reverse=True)
            ranked = ranked if request.multi_label else ranked[:1]
            return [LabelScoreDTO(label=label, confidence=round(score, 3)) for label, score in ranked]

        async def compute() -> Result[ClassificationDTO]:
            labels, reply = await self._ask(
                prompts.classification(request.labels, request.multi_label), request.text,
                ClassificationAnswer, convert)
            return ClassificationDTO(**self._source(reply), labels=labels), self._fallback_messages(reply)

        return await self._cached(Operation.CLASSIFICATION, request, ClassificationDTO, compute)

    async def extract_entities(self, request: EntitiesRequest) -> Result[EntitiesDTO]:
        lowered = request.text.lower()

        def convert(answer: FoundTextAnswer) -> list[EntityDTO]:
            seen, entities = set(), []
            for item in answer.entities:
                text = item.text.strip()
                # Only what is really in the text: a model sometimes "corrects" or invents names.
                if not text or text.lower() not in lowered:
                    continue
                entity_type = EntityType.__members__.get(item.type.strip().upper(), EntityType.OTHER)
                if (entity_type, text.lower()) not in seen:
                    seen.add((entity_type, text.lower()))
                    entities.append(EntityDTO(type=entity_type, text=text))
            return entities

        async def compute() -> Result[EntitiesDTO]:
            entities, reply = await self._ask(prompts.entities(), request.text, FoundTextAnswer, convert)
            return EntitiesDTO(**self._source(reply), entities=entities), self._fallback_messages(reply)

        return await self._cached(Operation.ENTITIES, request, EntitiesDTO, compute)

    async def keywords(self, request: KeywordsRequest) -> Result[KeywordsDTO]:
        def convert(answer: KeywordsAnswer) -> list[str]:
            unique = list(dict.fromkeys(keyword.strip() for keyword in answer.keywords if keyword.strip()))
            if not unique:
                raise ValueError('"keywords" must be a non-empty list')
            return unique[:request.max_keywords]

        async def compute() -> Result[KeywordsDTO]:
            keywords, reply = await self._ask(prompts.keywords(request.max_keywords), request.text,
                                              KeywordsAnswer, convert)
            return KeywordsDTO(**self._source(reply), keywords=keywords), self._fallback_messages(reply)

        return await self._cached(Operation.KEYWORDS, request, KeywordsDTO, compute)

    async def redact(self, request: RedactionRequest) -> Result[RedactionDTO]:
        """
        Regular expressions first (exact, free), then the LLM for what has no
        fixed shape. Never cached: the result lists the personal data found.
        """
        wanted = set(request.types) if request.types else set(PiiType)
        spans: list[Span] = [span for span in find_regex_pii(request.text) if span.type in wanted]
        source: dict = {"provider": "regex", "model": None, "created_date": utc_now()}
        messages: list[Message] = []

        llm_types = wanted & LLM_PII_TYPES
        if request.use_llm and llm_types:
            def convert(answer: FoundTextAnswer) -> list[Span]:
                found: list[Span] = []
                for item in answer.entities:
                    pii_type = PiiType.__members__.get(item.type.strip().upper())
                    if pii_type in llm_types:
                        found += locate(request.text, item.text, pii_type)
                return found

            llm_spans, reply = await self._ask(prompts.personal_data(), request.text, FoundTextAnswer, convert)
            spans += llm_spans
            source = self._source(reply)
            messages = self._fallback_messages(reply)

        kept = resolve_overlaps(spans)
        dto = RedactionDTO(
            **source,
            redacted_text=mask(request.text, kept),
            entities=[
                PiiMatchDTO(type=span.type, text=request.text[span.start:span.end], start=span.start, end=span.end)
                for span in kept
            ],
        )
        return dto, messages

    # --- Asking the LLM ------------------------------------------------------

    async def _ask(
            self,
            system: str,
            text: str,
            answer_type: type[A],
            convert: Callable[[A], R],
    ) -> tuple[R, FallbackReply]:
        """
        Ask for JSON, validate it as `answer_type`, then `convert` it (which may
        raise ValueError too). A bad answer gets one more try with the reason
        attached; a second bad answer is the provider's failure (502).
        """
        ai = self._ai_factory()
        messages = [{"role": "system", "content": system}, {"role": "user", "content": prompts.fence(text)}]
        for attempt in range(1, JSON_ATTEMPTS + 1):
            reply = await ai.run({
                "messages": messages,
                "temperature": 0,
                "max_tokens": MAX_ANSWER_TOKENS,
                "response_format": {"type": "json_object"},
            })
            try:
                return convert(answer_type.model_validate(parse_json_object(reply.text))), reply
            except (ValueError, ValidationError) as exc:
                reason = str(exc).splitlines()[0][:300]
                logger.warning("%s gave an unusable answer (attempt %s): %s", reply.provider, attempt, reason)
                messages = messages + [
                    {"role": "assistant", "content": reply.text[:2_000]},
                    {"role": "user", "content": f"That reply could not be used: {reason}. "
                                                "Reply again with only the JSON object described."},
                ]
        raise UpstreamError("The AI provider's answer was not in the expected format. Try again.")

    @staticmethod
    def _source(reply: FallbackReply) -> dict:
        return {"provider": reply.provider, "model": reply.model, "created_date": utc_now()}

    @staticmethod
    def _fallback_messages(reply: FallbackReply) -> list[Message]:
        if not reply.fell_back:
            return []
        failed = ", ".join(reply.failed)
        return [Message(type=MessageType.INFO, value=f"Answered by {reply.provider}; {failed} was unavailable.")]

    # --- Cache ---------------------------------------------------------------

    @staticmethod
    def cache_key(operation: Operation, request: BaseModel) -> str:
        return hashlib.sha256(f"{operation.value}:{request.model_dump_json()}".encode()).hexdigest()

    async def _cached(
            self,
            operation: Operation,
            request: BaseModel,
            dto_type: type[D],
            compute: Callable[[], Awaitable[Result[D]]],
    ) -> Result[D]:
        if not self.cache_enabled:
            return await compute()

        key = self.cache_key(operation, request)
        hit = await self.cache.get(key)
        if hit is not None:
            return dto_type.model_validate_json(hit.result), [
                Message(type=MessageType.INFO, value="Served from cache.")]

        dto, messages = await compute()
        await self.cache.put(key, operation, dto.model_dump_json(), dto.created_date)
        return dto, messages

    # --- Shaping -------------------------------------------------------------

    @staticmethod
    def build_response(response_type: type[ApiResponse], data_name: str, result: Result[D]) -> ApiResponse:
        """`response_type` is the domain's alias, e.g. SummaryResponse = ApiResponse[SummaryDTO, NoMetadata]."""
        dto, messages = result
        return response_type.of(data_name, dto, NoMetadata(), messages=messages)
