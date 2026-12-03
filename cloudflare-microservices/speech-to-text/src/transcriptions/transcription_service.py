import hashlib
import logging
from typing import Optional
from uuid import uuid4

from wiltech_labs_core import InvalidInputError, NotConfiguredError, TooManyRequestsError, UpstreamError
from wiltech_labs_rest import Message, MessageType, NoMetadata, utc_now

from transcriptions.enums import SttProvider
from transcriptions.providers.base import Audio, Segment, Transcriber, Transcript
from transcriptions.schemas import SegmentDTO, TranscriptionDTO, TranscriptionResponse
from transcriptions.subtitles import to_vtt
from transcriptions.transcription_cache_repository import TranscriptionCacheRepository

logger = logging.getLogger(__name__)

TRANSCRIPTION_DATA_NAME = "transcription"


class TranscriptionService:
    """Providers in STT_PROVIDERS order, skipping ones the file is too big for; cached by audio hash."""

    def __init__(self, transcribers: list[Transcriber], cache: TranscriptionCacheRepository) -> None:
        self.transcribers = transcribers
        self.cache = cache

    async def transcribe(self, audio: Audio, requested: Optional[SttProvider]) -> tuple[TranscriptionDTO, list[Message]]:
        digest = hashlib.sha256(audio.content).hexdigest()
        cache_key = hashlib.sha256(f"{digest}:{audio.language or ''}".encode()).hexdigest()

        cached = await self.cache.get(cache_key)
        if cached is not None:
            dto = TranscriptionDTO.model_validate_json(cached)
            if requested is None or dto.provider == requested:
                dto = dto.model_copy(update={"name": audio.name, "cached": True})
                return dto, [Message(type=MessageType.INFO, value="Served from cache.")]

        transcript, provider, failed = await self._with_fallback(audio, requested)
        segments = transcript.segments or ([Segment(0.0, transcript.duration or 0.0, transcript.text)]
                                           if transcript.text else [])
        dto = TranscriptionDTO(
            id=str(uuid4()), name=audio.name, size_bytes=len(audio.content), sha256=digest,
            provider=provider, model=transcript.model, language=transcript.language,
            duration=transcript.duration, text=transcript.text,
            segments=[SegmentDTO(start=s.start, end=s.end, text=s.text) for s in segments],
            vtt=to_vtt(segments), created_date=utc_now(),
        )
        await self.cache.put(cache_key, dto.model_dump_json(), dto.created_date)

        messages = []
        if failed:
            messages.append(Message(type=MessageType.INFO, value=(
                f"Transcribed by {provider.value}; {', '.join(p.value for p in failed)} failed or was rate-limited.")))
        if not dto.text:
            messages.append(Message(type=MessageType.WARNING, value="No speech was found in the audio."))
        return dto, messages

    async def _with_fallback(self, audio: Audio, requested: Optional[SttProvider]) -> tuple[Transcript, SttProvider, list]:
        configured = [t for t in self.transcribers if requested is None or t.provider == requested]
        if not configured:
            raise NotConfiguredError(
                f"Speech-to-text provider {requested.value} isn't configured" if requested else
                "No speech-to-text provider is configured: set GROQ_API_KEY, or CF_AI_ACCOUNT_ID and CF_AI_API_TOKEN")
        able = [t for t in configured if len(audio.content) <= t.max_bytes]
        if not able:
            biggest = max(t.max_bytes for t in configured) // (1024 * 1024)
            raise InvalidInputError(f"The audio is too large; the configured providers accept up to {biggest} MB. "
                                    "Split long recordings into parts.")

        failed: list[SttProvider] = []
        rate_limited: list[TooManyRequestsError] = []
        for transcriber in able:
            try:
                return await transcriber.transcribe(audio), transcriber.provider, failed
            except TooManyRequestsError as exc:
                rate_limited.append(exc)
            except UpstreamError as exc:
                logger.warning("STT provider %s failed: %s", transcriber.provider.value, exc.detail)
            failed.append(transcriber.provider)

        if len(rate_limited) == len(able):
            waits = [exc.retry_after for exc in rate_limited if exc.retry_after]
            raise TooManyRequestsError("Every speech-to-text provider is rate-limited. Try again later.",
                                       retry_after=min(waits) if waits else 60)
        raise UpstreamError("The speech-to-text providers are unavailable at the moment. Try again shortly.")

    @staticmethod
    def build_response(result: tuple[TranscriptionDTO, list[Message]]) -> TranscriptionResponse:
        dto, messages = result
        return TranscriptionResponse.of(TRANSCRIPTION_DATA_NAME, dto, NoMetadata(), messages=messages)
