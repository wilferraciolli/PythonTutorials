from dataclasses import dataclass
from typing import Optional, Protocol, Sequence

from conversions.enums import Converter


@dataclass(frozen=True)
class SourceFile:
    name: str
    mime_type: str
    content: bytes


@dataclass(frozen=True)
class ConvertedFile:
    """One file's outcome: Markdown, or the reason it couldn't be converted."""
    name: str
    markdown: Optional[str] = None
    tokens: Optional[int] = None
    error: Optional[str] = None


class MarkdownConverter(Protocol):
    """
    Turns files into Markdown. One result per file, in the same order. A file
    that can't be converted is a result with `error`, not an exception; an
    exception means the converter itself failed (UpstreamError).
    """
    kind: Converter

    async def convert(self, files: Sequence[SourceFile]) -> list[ConvertedFile]: ...
