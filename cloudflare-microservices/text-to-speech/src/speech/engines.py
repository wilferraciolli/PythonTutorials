"""
Speech engines. Both return MP3 bytes.

- AuraEngine: Workers AI Deepgram Aura (@cf/deepgram/aura-2-en, aura-2-es). It
  answers raw audio, not JSON, so it has its own client instead of
  wiltech-labs-ai's get_ai: the REST API anywhere, the AI binding in a Worker.
- OpenAiSpeechEngine: any OpenAI-compatible POST /audio/speech, e.g.
  openedai-speech, Kokoro-FastAPI or Piper behind such a wrapper on the home
  server (through a Cloudflare Tunnel), or a hosted provider.
"""
import logging
from typing import Any, Optional, Protocol

import httpx
from wiltech_labs_core import InvalidInputError, TooManyRequestsError, UpstreamError

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 60

# Aura models per language, with their voices (from the Workers AI model schemas).
AURA = {
    "en": ("@cf/deepgram/aura-2-en", "luna", {
        "amalthea", "andromeda", "apollo", "arcas", "aries", "asteria", "athena", "atlas", "aurora", "callista",
        "cora", "cordelia", "delia", "draco", "electra", "harmonia", "helena", "hera", "hermes", "hyperion", "iris",
        "janus", "juno", "jupiter", "luna", "mars", "minerva", "neptune", "odysseus", "ophelia", "orion", "orpheus",
        "pandora", "phoebe", "pluto", "saturn", "thalia", "theia", "vesta", "zeus"}),
    "es": ("@cf/deepgram/aura-2-es", "aquila", {
        "sirio", "nestor", "carina", "celeste", "alvaro", "diana", "aquila", "selena", "estrella", "javier"}),
}


class Engine(Protocol):
    name: str

    def supports(self, language: str) -> bool: ...

    def model_for(self, language: str) -> str: ...

    async def speak(self, text: str, language: str, voice: Optional[str]) -> bytes: ...


def _check_status(name: str, response: httpx.Response) -> None:
    if response.status_code == 429:
        raise TooManyRequestsError(f"{name} rate limit reached", retry_after=60)
    if response.status_code >= 400:
        logger.warning("%s failed (%s): %s", name, response.status_code, response.text[:300])
        raise UpstreamError(f"{name} returned {response.status_code}")


class AuraEngine:
    name = "CLOUDFLARE"

    def __init__(self, account_id: Optional[str] = None, api_token: Optional[str] = None, binding: Any = None,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._account_id, self._api_token, self._binding = account_id, api_token, binding
        self._transport = transport

    def supports(self, language: str) -> bool:
        return language.split("-")[0] in AURA

    def model_for(self, language: str) -> str:
        return AURA[language.split("-")[0]][0]

    def _inputs(self, text: str, language: str, voice: Optional[str]) -> tuple[str, dict]:
        model, default_voice, voices = AURA[language.split("-")[0]]
        speaker = (voice or default_voice).lower()
        if speaker not in voices:
            raise InvalidInputError(f"Unknown voice {speaker!r} for {language}; use one of {', '.join(sorted(voices))}.")
        return model, {"text": text, "speaker": speaker, "encoding": "mp3"}

    async def speak(self, text: str, language: str, voice: Optional[str]) -> bytes:
        model, inputs = self._inputs(text, language, voice)
        if self._binding is not None:
            return await self._speak_binding(model, inputs)
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(
                    f"https://api.cloudflare.com/client/v4/accounts/{self._account_id}/ai/run/{model}",
                    headers={"Authorization": f"Bearer {self._api_token}"}, json=inputs)
        except httpx.HTTPError as exc:
            raise UpstreamError("Workers AI could not be reached") from exc
        _check_status("Workers AI", response)
        if response.headers.get("content-type", "").startswith("application/json"):
            raise UpstreamError("Workers AI answered JSON instead of audio")
        return response.content

    async def _speak_binding(self, model: str, inputs: dict) -> bytes:
        # In a Worker env.AI.run returns a ReadableStream of MP3; a JS Response reads it whole.
        from js import Object, Response  # only exists inside a Worker
        from pyodide.ffi import to_js
        try:
            stream = await self._binding.run(model, to_js(inputs, dict_converter=Object.fromEntries))
            buffer = await Response.new(stream).arrayBuffer()
        except Exception as exc:  # a JS error from the binding
            raise UpstreamError("Workers AI could not generate the audio") from exc
        return bytes(buffer.to_py())


class OpenAiSpeechEngine:
    """POST {base_url}/audio/speech, as OpenAI defines it; any language the server's voice speaks."""
    name = "OPENAI"

    def __init__(self, base_url: str, api_key: str, model: str, default_voice: str,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = base_url.rstrip("/") + "/audio/speech"
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self.model, self.default_voice = model, default_voice
        self._transport = transport

    def supports(self, language: str) -> bool:
        return True  # the voice decides the language

    def model_for(self, language: str) -> str:
        return self.model

    async def speak(self, text: str, language: str, voice: Optional[str]) -> bytes:
        body = {"model": self.model, "input": text, "voice": voice or self.default_voice, "response_format": "mp3"}
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, headers=self._headers, json=body)
        except httpx.HTTPError as exc:
            raise UpstreamError("The speech server could not be reached") from exc
        _check_status("The speech server", response)
        return response.content
