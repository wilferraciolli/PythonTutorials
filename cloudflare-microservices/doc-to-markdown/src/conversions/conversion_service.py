import hashlib
from collections import defaultdict
from typing import Optional

from wiltech_labs_core import InvalidInputError
from wiltech_labs_rest import API_PREFIX, Link, Message, MessageType, NoMetadata, utc_now

from conversions.constants import (
    CONVERSIONS_DATA_NAME,
    FORMATS_DATA_NAME,
    LINK_CREATE_CONVERSION,
    LINK_FORMATS,
    MAX_CACHED_MARKDOWN_CHARS,
    MAX_FILES,
)
from conversions.conversion_cache_repository import ConversionCacheRepository
from conversions.converters.base import ConvertedFile, MarkdownConverter, SourceFile
from conversions.converters.factory import require
from conversions.enums import ConversionStatus, Converter
from conversions.formats import FORMATS, format_for
from conversions.schemas import ConversionDTO, ConversionListResponse, FormatDTO, FormatListResponse

CONVERSIONS_URL = f"{API_PREFIX}/conversions"

# BASIC first: when both can read a format (html, csv), the local one needs no
# network call, uses no quota, and the file never leaves this service.
PREFERENCE = (Converter.BASIC, Converter.CLOUDFLARE)


class ConversionService:
    def __init__(self, converters: dict[Converter, MarkdownConverter], cache: ConversionCacheRepository) -> None:
        self.converters = converters
        self.cache = cache

    async def convert(
            self, files: list[SourceFile], requested: Optional[Converter],
    ) -> tuple[list[ConversionDTO], list[Message]]:
        if not files:
            raise InvalidInputError("Send at least one file in the `files` field.")
        if len(files) > MAX_FILES:
            raise InvalidInputError(f"Send at most {MAX_FILES} files per request.")
        if requested is not None:
            require(self.converters, requested)  # 503 when asked for one that isn't configured

        now = utc_now()
        results: list[Optional[ConversionDTO]] = [None] * len(files)
        to_convert: dict[Converter, list[tuple[int, SourceFile, str]]] = defaultdict(list)

        for index, source in enumerate(files):
            digest = hashlib.sha256(source.content).hexdigest()
            kind, reason = self._choose(source, requested)
            if kind is None:
                results[index] = self._dto(source, digest, None, ConvertedFile(source.name, error=reason), now)
                continue
            hit = await self.cache.get(self._cache_key(kind, digest))
            if hit is not None:
                converted = ConvertedFile(source.name, markdown=hit.markdown, tokens=hit.tokens)
                results[index] = self._dto(source, digest, kind, converted, hit.created_date, cached=True)
            else:
                to_convert[kind].append((index, source, digest))

        # One call per converter for all of its files.
        for kind, batch in to_convert.items():
            converted_files = await self.converters[kind].convert([source for _, source, _ in batch])
            for (index, source, digest), converted in zip(batch, converted_files):
                results[index] = self._dto(source, digest, kind, converted, now)
                if converted.error is None and len(converted.markdown or "") <= MAX_CACHED_MARKDOWN_CHARS:
                    await self.cache.put(self._cache_key(kind, digest), kind, converted.markdown or "",
                                         converted.tokens, now)

        dtos = [result for result in results if result is not None]
        return dtos, self._messages(dtos)

    def _choose(self, source: SourceFile, requested: Optional[Converter]) -> tuple[Optional[Converter], str]:
        found = format_for(source.name)
        if found is None:
            return None, "Unsupported file type. GET /api/conversions/formats lists what can be converted."
        if requested is not None:
            if requested not in found.converters:
                return None, f"The {requested.value} converter can't read .{found.extension} files."
            return requested, ""
        for kind in PREFERENCE:
            if kind in found.converters and kind in self.converters:
                return kind, ""
        return None, (f".{found.extension} needs the CLOUDFLARE converter, which isn't configured "
                      "(CF_AI_ACCOUNT_ID and CF_AI_API_TOKEN, or the AI binding in a Worker).")

    @staticmethod
    def _cache_key(kind: Converter, digest: str) -> str:
        return hashlib.sha256(f"{kind.value}:{digest}".encode()).hexdigest()

    @staticmethod
    def _dto(source: SourceFile, digest: str, kind: Optional[Converter], converted: ConvertedFile,
             created_date, cached: bool = False) -> ConversionDTO:
        failed = converted.error is not None
        return ConversionDTO(
            name=source.name,
            mime_type=source.mime_type,
            size_bytes=len(source.content),
            sha256=digest,
            status=ConversionStatus.FAILED if failed else ConversionStatus.CONVERTED,
            converter=kind,
            markdown=None if failed else converted.markdown,
            tokens=converted.tokens,
            error=converted.error,
            cached=cached,
            created_date=created_date,
        )

    @staticmethod
    def _messages(dtos: list[ConversionDTO]) -> list[Message]:
        messages = []
        failed = sum(dto.status == ConversionStatus.FAILED for dto in dtos)
        if failed:
            messages.append(Message(type=MessageType.WARNING,
                                    value=f"{failed} of {len(dtos)} files could not be converted; see each `error`."))
        cached = sum(dto.cached for dto in dtos)
        if cached:
            messages.append(Message(type=MessageType.INFO, value=f"{cached} of {len(dtos)} served from cache."))
        return messages

    # --- Shaping -------------------------------------------------------------

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {
            LINK_CREATE_CONVERSION: Link(href=CONVERSIONS_URL, method="POST"),
            LINK_FORMATS: Link(href=f"{CONVERSIONS_URL}/formats", method="GET"),
        }

    def build_response(self, result: tuple[list[ConversionDTO], list[Message]]) -> ConversionListResponse:
        dtos, messages = result
        return ConversionListResponse.of(CONVERSIONS_DATA_NAME, dtos, NoMetadata(),
                                         meta_links=self.build_meta_links(), messages=messages)

    def build_formats_response(self) -> FormatListResponse:
        formats = [
            FormatDTO(
                extension=found.extension,
                mime_type=found.mime_type,
                converters=[kind for kind in PREFERENCE if kind in found.converters],
                available=any(kind in self.converters for kind in found.converters),
                note=found.note or None,
            )
            for found in FORMATS.values()
        ]
        return FormatListResponse.of(FORMATS_DATA_NAME, formats, NoMetadata(), meta_links=self.build_meta_links())
