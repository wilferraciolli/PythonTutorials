"""
Groq's OpenAI-compatible /audio/transcriptions. wiltech-labs-ai covers chat
only, so this small client lives here; move it into the library when a second
service needs transcription.
"""
import logging
from typing import Optional

import httpx
from wiltech_labs_core import TooManyRequestsError, UpstreamError

from transcriptions.enums import SttProvider
from transcriptions.providers.base import Audio, Segment, Transcript

logger = logging.getLogger(__name__)

# Groq's free tier accepts files up to 25 MB.
GROQ_MAX_BYTES = 25 * 1024 * 1024
TIMEOUT_SECONDS = 180


class GroqWhisper:
    provider = SttProvider.GROQ
    max_bytes = GROQ_MAX_BYTES

    def __init__(self, api_key: str, base_url: str, model: str,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = base_url.rstrip("/") + "/audio/transcriptions"
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self.model = model
        self._transport = transport

    async def transcribe(self, audio: Audio) -> Transcript:
        form = {"model": self.model, "response_format": "verbose_json", "temperature": "0"}
        if audio.language:
            form["language"] = audio.language
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, headers=self._headers, data=form,
                                             files={"file": (audio.name, audio.content, audio.mime_type)})
        except httpx.HTTPError as exc:
            raise UpstreamError("Could not reach Groq") from exc

        if response.status_code == 429:
            retry = response.headers.get("retry-after")
            raise TooManyRequestsError("Groq audio limit reached",
                                       retry_after=int(float(retry)) if retry and retry.replace(".", "", 1).isdigit() else None)
        if response.status_code >= 400:
            logger.warning("Groq transcription failed (%s): %s", response.status_code, response.text[:300])
            raise UpstreamError(f"Groq returned {response.status_code}")

        body = response.json()
        return Transcript(
            model=self.model,
            text=(body.get("text") or "").strip(),
            language=body.get("language"),
            duration=body.get("duration"),
            segments=[Segment(float(s["start"]), float(s["end"]), str(s.get("text", "")).strip())
                      for s in body.get("segments") or []],
        )
