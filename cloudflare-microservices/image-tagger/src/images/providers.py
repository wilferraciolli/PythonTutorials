"""
Vision backends. Each takes an image and a prompt and returns the model's raw
text; the service owns the prompt, the JSON validation and the fallback.
"""
import base64
import logging
from dataclasses import dataclass
from typing import Optional, Protocol

import httpx
from wiltech_labs_ai import chat_completion
from wiltech_labs_core import TooManyRequestsError, UpstreamError

logger = logging.getLogger(__name__)

IMAGE_TYPES = frozenset({"image/png", "image/jpeg", "image/webp", "image/gif"})


@dataclass(frozen=True)
class Image:
    name: str
    mime_type: str
    content: bytes


class VisionBackend(Protocol):
    name: str
    model: str
    max_bytes: int

    async def ask(self, image: Image, prompt: str) -> str: ...


class GroqVision:
    """Llama 4 Scout on Groq, OpenAI-style image_url with a data URL (4 MB limit), JSON mode."""
    name = "GROQ"
    max_bytes = 4 * 1024 * 1024

    def __init__(self, api_key: str, base_url: str, model: str,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.api_key, self.base_url, self.model = api_key, base_url, model
        self._transport = transport

    async def ask(self, image: Image, prompt: str) -> str:
        data_url = f"data:{image.mime_type};base64,{base64.b64encode(image.content).decode()}"
        payload = {"model": self.model, "temperature": 0, "response_format": {"type": "json_object"},
                   "messages": [{"role": "user", "content": [
                       {"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": data_url}}]}]}
        message = await chat_completion(self.api_key, self.base_url, payload, self._transport)
        return message.get("content") or ""


class GeminiVision:
    """Gemini generateContent with the image inline, JSON response."""
    name = "GEMINI"
    max_bytes = 14 * 1024 * 1024
    URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, api_key: str, model: str, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.api_key, self.model = api_key, model
        self._transport = transport

    async def ask(self, image: Image, prompt: str) -> str:
        body = {"contents": [{"parts": [
                    {"inline_data": {"mime_type": image.mime_type, "data": base64.b64encode(image.content).decode()}},
                    {"text": prompt}]}],
                "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
        try:
            async with httpx.AsyncClient(timeout=60, transport=self._transport) as client:
                response = await client.post(self.URL.format(model=self.model), json=body,
                                             headers={"x-goog-api-key": self.api_key})
        except httpx.HTTPError as exc:
            raise UpstreamError("Could not reach Gemini") from exc
        if response.status_code == 429:
            raise TooManyRequestsError("Gemini rate limit reached")
        if response.status_code >= 400:
            logger.warning("Gemini failed (%s): %s", response.status_code, response.text[:300])
            raise UpstreamError(f"Gemini returned {response.status_code}")
        try:
            return "".join(p.get("text", "") for p in response.json()["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError, TypeError) as exc:
            raise UpstreamError("Gemini's answer was empty") from exc
