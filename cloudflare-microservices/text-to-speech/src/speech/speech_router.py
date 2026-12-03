from fastapi import APIRouter, Depends, Request, Response
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import get_config, get_file_store

from speech.engines import AuraEngine, Engine, OpenAiSpeechEngine
from speech.schemas import Delivery, SpeechRequest, SpeechResponse
from speech.speech_service import MP3, SpeechService

api = APIRouter(tags=["speech"])
# Public: stored MP3s, addressed by an unguessable hash of what was said.
audio = APIRouter(tags=["audio"])


def get_engines(request: Request) -> list[Engine]:
    """TTS_PROVIDERS order (default CLOUDFLARE,OPENAI); an engine without its settings is skipped."""
    engines: list[Engine] = []
    env = request.scope.get("env")
    for name in (get_config(request, "TTS_PROVIDERS") or "CLOUDFLARE,OPENAI").upper().split(","):
        name = name.strip()
        if name == "CLOUDFLARE":
            if env is not None and hasattr(env, "AI"):
                engines.append(AuraEngine(binding=env.AI))
            elif get_config(request, "CF_AI_ACCOUNT_ID") and get_config(request, "CF_AI_API_TOKEN"):
                engines.append(AuraEngine(get_config(request, "CF_AI_ACCOUNT_ID"), get_config(request, "CF_AI_API_TOKEN")))
        elif name == "OPENAI" and get_config(request, "TTS_OPENAI_BASE_URL"):
            engines.append(OpenAiSpeechEngine(
                get_config(request, "TTS_OPENAI_BASE_URL"), get_config(request, "TTS_OPENAI_API_KEY") or "none",
                get_config(request, "TTS_OPENAI_MODEL") or "tts-1", get_config(request, "TTS_OPENAI_VOICE") or "alloy"))
    return engines


def get_speech_service(request: Request) -> SpeechService:
    return SpeechService(get_engines(request), get_file_store(request),
                         get_config(request, "PUBLIC_BASE_URL") or str(request.base_url))


@api.post("/speech", dependencies=[Depends(require_api_key("speech:create"))],
          responses={200: {"content": {"application/json": {}, MP3: {}}}})
async def create_speech(body: SpeechRequest, service: SpeechService = Depends(get_speech_service)) -> SpeechResponse:
    """Text to MP3. delivery=LINK (default) stores it and returns audio_url; AUDIO returns the MP3 itself."""
    dto, data, messages = await service.speak(body)
    if body.delivery == Delivery.AUDIO:
        return Response(data, media_type=MP3, headers={"Content-Disposition": 'inline; filename="speech.mp3"'})
    return service.build_response(dto, messages)


@audio.get("/audio/{digest}.mp3")
async def get_audio(digest: str, service: SpeechService = Depends(get_speech_service)) -> Response:
    stored = await service.audio(digest)
    # The same hash always means the same audio.
    return Response(stored.data, media_type=MP3, headers={"Cache-Control": "public, max-age=31536000, immutable"})
