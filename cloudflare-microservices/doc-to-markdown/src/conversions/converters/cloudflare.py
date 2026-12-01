"""
Workers AI `toMarkdown`, two ways:

- CloudflareRestConverter: POST /accounts/{id}/ai/tomarkdown (multipart, field
  `files` once per file). Works from anywhere: uvicorn, Docker, a Worker.
- CloudflareBindingConverter: `env.AI.toMarkdown([{name, blob}])` inside a
  Worker. No token, no network hop. The only Pyodide-specific code here.

Both return one item per file: {name, format: "markdown" | "error", tokens, data, error}.
"""
import logging
from typing import Any, Optional, Sequence

import httpx
from wiltech_labs_core import UpstreamError

from conversions.converters.base import ConvertedFile, SourceFile
from conversions.enums import Converter

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 120


def _to_converted(item: dict[str, Any], fallback_name: str) -> ConvertedFile:
    name = item.get("name") or fallback_name
    if item.get("format") == "error" or item.get("error"):
        return ConvertedFile(name=name, error=str(item.get("error") or "Cloudflare could not convert this file"))
    return ConvertedFile(name=name, markdown=item.get("data") or "", tokens=item.get("tokens"))


def _match_results(files: Sequence[SourceFile], items: list[dict[str, Any]]) -> list[ConvertedFile]:
    if len(items) != len(files):
        logger.warning("toMarkdown returned %s results for %s files", len(items), len(files))
        raise UpstreamError("Cloudflare returned an unexpected number of results")
    return [_to_converted(item, source.name) for item, source in zip(items, files)]


class CloudflareRestConverter:
    kind = Converter.CLOUDFLARE

    def __init__(self, account_id: str, api_token: str,
                 transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/tomarkdown"
        self._headers = {"Authorization": f"Bearer {api_token}"}
        self._transport = transport  # tests pass an httpx.MockTransport

    async def convert(self, files: Sequence[SourceFile]) -> list[ConvertedFile]:
        multipart = [("files", (source.name, source.content, source.mime_type)) for source in files]
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, transport=self._transport) as client:
                response = await client.post(self._url, headers=self._headers, files=multipart)
        except httpx.HTTPError as exc:
            logger.warning("toMarkdown request failed: %r", exc)
            raise UpstreamError("Could not reach Cloudflare Workers AI") from exc

        # The provider's body goes to the log, not to the API client.
        if response.status_code >= 400:
            logger.warning("toMarkdown failed (%s): %s", response.status_code, response.text[:300])
            raise UpstreamError(f"Cloudflare Workers AI returned {response.status_code}")
        body = response.json()
        if not body.get("success"):
            logger.warning("toMarkdown failed: %s", str(body.get("errors"))[:300])
            raise UpstreamError("Cloudflare Workers AI could not convert the files")
        return _match_results(files, list(body.get("result") or []))


class CloudflareBindingConverter:
    kind = Converter.CLOUDFLARE

    def __init__(self, ai_binding: Any) -> None:
        self._ai = ai_binding

    async def convert(self, files: Sequence[SourceFile]) -> list[ConvertedFile]:
        from js import Blob, Object, Uint8Array  # only exists inside a Worker
        from pyodide.ffi import to_js

        documents = [
            {
                "name": source.name,
                "blob": Blob.new([Uint8Array.new(source.content)], to_js({"type": source.mime_type},
                                                                       dict_converter=Object.fromEntries)),
            }
            for source in files
        ]
        try:
            result = await self._ai.toMarkdown(to_js(documents, dict_converter=Object.fromEntries))
        except Exception as exc:  # a JS error from the binding
            logger.warning("env.AI.toMarkdown failed: %r", exc)
            raise UpstreamError("Cloudflare Workers AI could not convert the files") from exc

        items = result.to_py() if hasattr(result, "to_py") else result
        return _match_results(files, list(items if isinstance(items, list) else [items]))
