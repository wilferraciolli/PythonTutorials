import hashlib
import json
from dataclasses import dataclass
from typing import Any, Optional

from wiltech_labs_core import Database, InvalidInputError
from wiltech_labs_rest import ApiResponse, Message, MessageType, NoMetadata, to_db_datetime, utc_now

from translations.engines import Engine
from translations.placeholders import protect, restore
from translations.schemas import (
    MAX_STRINGS, MAX_TOTAL_CHARS, EngineName, I18nDTO, I18nRequest, TranslatedItemDTO, TranslationDTO,
    TranslationRequest,
)

# A batch per LLM call: small enough for a reliable JSON answer and Groq's per-minute token limit.
BATCH_STRINGS = 40
BATCH_CHARS = 6_000


@dataclass
class _Result:
    items: list[TranslatedItemDTO]
    source: Optional[str]
    provider: Optional[str]
    model: Optional[str]
    fell_back_from: tuple[str, ...]


class TranslationCache:
    """SQL for `translation_cache`. Stores the marker-protected translation, so `{name}` values don't split it."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, key: str) -> Optional[tuple[str, Optional[str]]]:
        row = await self.db.fetch_one("SELECT translated, detected_source FROM translation_cache WHERE cache_key = ?",
                                      (key,))
        return (row["translated"], row["detected_source"]) if row else None

    async def put(self, key: str, translated: str, detected_source: Optional[str]) -> None:
        await self.db.execute(
            "INSERT OR IGNORE INTO translation_cache (cache_key, translated, detected_source, created_date) "
            "VALUES (?, ?, ?, ?)", (key, translated, detected_source, to_db_datetime(utc_now())))


class TranslationService:
    def __init__(self, engines: dict[EngineName, Engine], cache: TranslationCache) -> None:
        self.engines = engines
        self.cache = cache

    async def translate(self, request: TranslationRequest) -> tuple[TranslationDTO, list[Message]]:
        texts = [request.text] if isinstance(request.text, str) else list(request.text)
        result = await self._translate(texts, request.source, request.target, request.engine, request.glossary)
        dto = TranslationDTO(source=result.source, target=request.target, engine=request.engine,
                             provider=result.provider, model=result.model, items=result.items)
        broken = [str(i) for i, item in enumerate(result.items) if not item.placeholders_ok]
        return dto, self._messages(result, broken, "strings at index")

    async def translate_i18n(self, request: I18nRequest) -> tuple[I18nDTO, list[Message]]:
        flat = self._flatten(request.messages)
        keys = [key for key, value in flat.items() if isinstance(value, str)]
        if not keys:
            raise InvalidInputError("The file has no string values to translate.")
        if len(keys) > MAX_STRINGS * 5 or sum(len(flat[k]) for k in keys) > MAX_TOTAL_CHARS * 5:
            raise InvalidInputError("The file is too big for one request; split it by section.")

        result = await self._translate([flat[k] for k in keys], request.source, request.target, request.engine,
                                       request.glossary)
        for key, item in zip(keys, result.items):
            flat[key] = item.translated
        broken = [key.replace("\u0000", ".") for key, item in zip(keys, result.items) if not item.placeholders_ok]
        dto = I18nDTO(source=result.source, target=request.target, engine=request.engine,
                      messages=self._unflatten(flat, request.messages), strings=len(keys),
                      cached=sum(item.cached for item in result.items), broken_placeholders=broken)
        return dto, self._messages(result, broken, "keys")

    async def _translate(self, texts: list[str], source: str, target: str, engine_name: EngineName,
                         glossary: dict[str, str]) -> _Result:
        engine = self.engines.get(engine_name)
        if engine is None:
            raise InvalidInputError(f"The {engine_name.value} engine isn't available here.")

        protected = [protect(text) for text in texts]
        outputs: list[Optional[str]] = [None] * len(texts)
        cached = [False] * len(texts)
        detected: Optional[str] = None if source == "auto" else source
        glossary_key = json.dumps(glossary, sort_keys=True, ensure_ascii=False)
        keys = [hashlib.sha256(f"{engine_name.value}|{source}|{target}|{glossary_key}|{p}".encode()).hexdigest()
                for p, _ in protected]

        pending: list[int] = []
        for index, (masked, _) in enumerate(protected):
            if not masked.strip() or source.split("-")[0] == target.split("-")[0]:
                outputs[index] = masked  # nothing to translate
                continue
            hit = await self.cache.get(keys[index])
            if hit is not None:
                outputs[index], cached[index] = hit[0], True
                detected = detected or hit[1]
            else:
                pending.append(index)

        provider = model = None
        fell_back: tuple[str, ...] = ()
        for batch in self._batches(pending, [protected[i][0] for i in range(len(texts))]):
            result = await engine.translate([protected[i][0] for i in batch], source, target, glossary)
            provider, model, fell_back = result.provider, result.model, fell_back or result.fell_back_from
            detected = detected or result.detected_source
            for index, translated in zip(batch, result.translations):
                outputs[index] = translated

        items = []
        for index, (text, (_, placeholders)) in enumerate(zip(texts, protected)):
            restored, intact = restore(outputs[index] or "", placeholders)
            if intact and index in pending:
                await self.cache.put(keys[index], outputs[index], detected)
            items.append(TranslatedItemDTO(text=text, translated=restored, placeholders_ok=intact,
                                           cached=cached[index]))
        return _Result(items, detected, provider, model, fell_back)

    @staticmethod
    def _batches(indexes: list[int], texts: list[str]) -> list[list[int]]:
        batches, current, size = [], [], 0
        for index in indexes:
            length = len(texts[index])
            if current and (len(current) >= BATCH_STRINGS or size + length > BATCH_CHARS):
                batches.append(current)
                current, size = [], 0
            current.append(index)
            size += length
        if current:
            batches.append(current)
        return batches

    @staticmethod
    def _messages(result: _Result, broken: list[str], what: str) -> list[Message]:
        messages = []
        if broken:
            messages.append(Message(type=MessageType.WARNING,
                                    value=f"Placeholders didn't survive in {what} {', '.join(broken[:20])}; "
                                          "check those translations."))
        if result.fell_back_from:
            messages.append(Message(type=MessageType.INFO, value=f"Answered by {result.provider}; "
                                                                 f"{', '.join(result.fell_back_from)} was unavailable."))
        return messages

    @staticmethod
    def _flatten(tree: dict[str, Any], prefix: str = "") -> dict[str, Any]:
        flat: dict[str, Any] = {}
        for key, value in tree.items():
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                flat.update(TranslationService._flatten(value, f"{path}\u0000"))
            else:
                flat[path] = value
        return flat

    @staticmethod
    def _unflatten(flat: dict[str, Any], shape: dict[str, Any], prefix: str = "") -> dict[str, Any]:
        """Rebuild `shape`'s structure (and key order) with the values from `flat`."""
        return {key: (TranslationService._unflatten(flat, value, f"{prefix}{key}\u0000")
                      if isinstance(value, dict) else flat[f"{prefix}{key}"])
                for key, value in shape.items()}

    @staticmethod
    def build_response(data_name: str, response_type: type[ApiResponse], result) -> ApiResponse:
        dto, messages = result
        return response_type.of(data_name, dto, NoMetadata(), messages=messages)
