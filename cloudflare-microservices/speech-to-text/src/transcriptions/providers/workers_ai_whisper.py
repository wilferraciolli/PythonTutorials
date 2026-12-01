"""
Workers AI Whisper through `get_ai(request, "cloudflare")` from wiltech-labs-ai:
the AI binding inside a Worker, the REST API elsewhere. Both take
{"audio": base64} and answer {text, segments, transcription_info}.
"""
import base64
import logging

from wiltech_labs_ai import AI
from wiltech_labs_core import UpstreamError

from transcriptions.enums import SttProvider
from transcriptions.providers.base import Audio, Segment, Transcript

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "@cf/openai/whisper-large-v3-turbo"
# Kept modest: the audio travels base64-encoded inside one JSON request.
WORKERS_AI_MAX_BYTES = 10 * 1024 * 1024


class WorkersAiWhisper:
    provider = SttProvider.CLOUDFLARE
    max_bytes = WORKERS_AI_MAX_BYTES

    def __init__(self, ai: AI, model: str = DEFAULT_MODEL) -> None:
        self._ai = ai
        self.model = model

    async def transcribe(self, audio: Audio) -> Transcript:
        inputs = {"audio": base64.b64encode(audio.content).decode()}
        if audio.language:
            inputs["language"] = audio.language
        try:
            result = await self._ai.run(self.model, inputs)
        except UpstreamError:
            raise
        except Exception as exc:  # a binding (JS) error
            logger.warning("Workers AI Whisper failed: %r", exc)
            raise UpstreamError("Workers AI could not transcribe the audio") from exc

        info = result.get("transcription_info") or {}
        return Transcript(
            model=self.model,
            text=(result.get("text") or "").strip(),
            language=info.get("language"),
            duration=info.get("duration"),
            segments=[Segment(float(s["start"]), float(s["end"]), str(s.get("text", "")).strip())
                      for s in result.get("segments") or []],
        )
