from starlette.requests import HTTPConnection
from wiltech_labs_ai import get_ai
from wiltech_labs_core import NotConfiguredError, get_config

from transcriptions.enums import SttProvider
from transcriptions.providers.base import Transcriber
from transcriptions.providers.groq_whisper import GroqWhisper
from transcriptions.providers.workers_ai_whisper import DEFAULT_MODEL, WorkersAiWhisper

DEFAULT_ORDER = "GROQ,CLOUDFLARE"
DEFAULT_GROQ_MODEL = "whisper-large-v3-turbo"


def get_transcribers(request: HTTPConnection) -> list[Transcriber]:
    """The configured providers in STT_PROVIDERS order; one without its credentials is skipped."""
    order = [SttProvider(name.strip().upper())
             for name in (get_config(request, "STT_PROVIDERS") or DEFAULT_ORDER).split(",") if name.strip()]
    transcribers: list[Transcriber] = []
    for provider in order:
        if provider == SttProvider.GROQ:
            key = get_config(request, "GROQ_API_KEY")
            if key:
                transcribers.append(GroqWhisper(
                    key, get_config(request, "GROQ_BASE_URL") or "https://api.groq.com/openai/v1",
                    get_config(request, "GROQ_STT_MODEL") or DEFAULT_GROQ_MODEL))
        elif provider == SttProvider.CLOUDFLARE:
            try:
                ai = get_ai(request, "cloudflare")  # binding in a Worker, REST with CF_AI_* elsewhere
            except NotConfiguredError:
                continue
            transcribers.append(WorkersAiWhisper(ai, get_config(request, "CF_STT_MODEL") or DEFAULT_MODEL))
    return transcribers
