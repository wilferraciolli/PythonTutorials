import base64
from typing import Optional

import httpx
from wiltech_labs_ai import chat_completion

from ocr.enums import OcrProvider
from ocr.providers.base import IMAGE_TYPES, TRANSCRIBE_PROMPT, OcrInput, OcrOutput, OcrPage

# Groq refuses base64 images over 4 MB.
MAX_IMAGE_BYTES = 4 * 1024 * 1024


class GroqVisionOcr:
    """A Groq vision model over the OpenAI-compatible API (chat_completion from wiltech-labs-ai)."""

    provider = OcrProvider.GROQ

    def __init__(self, api_key: str, base_url: str, model: str,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self.api_key, self.base_url, self.model = api_key, base_url, model
        self._transport = transport

    def supports(self, source: OcrInput) -> bool:
        return source.mime_type in IMAGE_TYPES and len(source.content) <= MAX_IMAGE_BYTES

    async def read(self, source: OcrInput) -> OcrOutput:
        data_url = f"data:{source.mime_type};base64,{base64.b64encode(source.content).decode()}"
        prompt = TRANSCRIBE_PROMPT + " Reply with the transcribed text only."
        if source.language:
            prompt += f" The text is probably in language '{source.language}'."
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url}},
            ]}],
        }
        # chat_completion raises UpstreamError on any error status, a 429 included.
        message = await chat_completion(self.api_key, self.base_url, payload, self._transport)
        return OcrOutput(model=self.model, pages=[OcrPage(page=1, text=(message.get("content") or "").strip())])
