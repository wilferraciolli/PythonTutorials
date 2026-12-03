import hashlib
import logging
from typing import Optional

from wiltech_labs_core import (
    FileStore, InvalidInputError, NotConfiguredError, NotFoundError, StoredFile, TooManyRequestsError, UpstreamError,
)
from wiltech_labs_rest import Message, MessageType, NoMetadata, utc_now

from speech.engines import Engine
from speech.schemas import SpeechDTO, SpeechRequest, SpeechResponse

logger = logging.getLogger(__name__)

MP3 = "audio/mpeg"


class SpeechService:
    """
    Engines in TTS_PROVIDERS order, skipping those that can't speak the
    language. The MP3 is stored under a hash of (engine, model, language,
    voice, text): the same request is never generated twice.
    """

    def __init__(self, engines: list[Engine], files: FileStore, base_url: str) -> None:
        self.engines = engines
        self.files = files
        self.base_url = base_url.rstrip("/")

    async def speak(self, request: SpeechRequest) -> tuple[SpeechDTO, bytes, list[Message]]:
        text = " ".join(request.text.split())
        candidates = [e for e in self.engines if request.provider is None or e.name == request.provider]
        if not candidates:
            raise NotConfiguredError(f"Speech engine {request.provider} isn't configured" if request.provider else
                                     "No speech engine is configured (see .env.example)")
        able = [e for e in candidates if e.supports(request.language)]
        if not able:
            raise InvalidInputError(f"No configured engine speaks '{request.language}'. Workers AI Aura covers en "
                                    "and es; add an OpenAI-compatible server (e.g. Piper) for other languages.")

        failed, limited = [], 0
        for engine in able:
            model = engine.model_for(request.language)
            digest = hashlib.sha256(
                f"{engine.name}|{model}|{request.language}|{request.voice or ''}|{text}".encode()).hexdigest()
            key = f"speech/{digest}.mp3"
            stored = await self.files.get(key)
            if stored is not None:
                return self._dto(request, engine.name, model, digest, stored.data, True, text), stored.data, [
                    Message(type=MessageType.INFO, value="Served from cache.")]
            try:
                audio = await engine.speak(text, request.language, request.voice)
            except TooManyRequestsError:
                limited += 1
                failed.append(engine.name)
                continue
            except UpstreamError as exc:
                logger.warning("speech engine %s failed: %s", engine.name, exc.detail)
                failed.append(engine.name)
                continue
            if not audio:
                failed.append(engine.name)
                continue
            await self.files.put(key, audio, MP3)
            messages = [Message(type=MessageType.INFO, value=f"Spoken by {engine.name}; {', '.join(failed)} failed.")] \
                if failed else []
            return self._dto(request, engine.name, model, digest, audio, False, text), audio, messages

        if limited == len(able):
            raise TooManyRequestsError("Every speech engine is rate-limited. Try again later.", retry_after=60)
        raise UpstreamError("The speech engines are unavailable at the moment. Try again shortly.")

    async def audio(self, digest: str) -> StoredFile:
        if not digest.isalnum() or len(digest) != 64:
            raise NotFoundError("Audio not found.")
        stored = await self.files.get(f"speech/{digest}.mp3")
        if stored is None:
            raise NotFoundError("Audio not found.")
        return stored

    def _dto(self, request, provider, model, digest, audio, cached, text) -> SpeechDTO:
        return SpeechDTO(audio_url=f"{self.base_url}/audio/{digest}.mp3", content_type=MP3, size_bytes=len(audio),
                         characters=len(text), language=request.language, voice=request.voice, provider=provider,
                         model=model, cached=cached, created_date=utc_now())

    @staticmethod
    def build_response(dto: SpeechDTO, messages: Optional[list[Message]] = None) -> SpeechResponse:
        return SpeechResponse.of("speech", dto, NoMetadata(), messages=messages)
