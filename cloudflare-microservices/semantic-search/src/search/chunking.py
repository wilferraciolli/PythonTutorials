"""
Split a document into overlapping chunks for embedding. bge embedding models
read about 512 tokens, so chunks stay under ~1,200 characters, split at the
largest natural boundary that fits: paragraph, then sentence, then word.
Overlap keeps a sentence that straddles two chunks findable from either.
"""
import re

CHUNK_CHARS = 1200
OVERLAP_CHARS = 200

_PARAGRAPHS = re.compile(r"\n\s*\n")
_SENTENCES = re.compile(r"(?<=[.!?])\s+")


def _pieces(text: str, limit: int) -> list[str]:
    """Paragraphs, with any paragraph over `limit` broken into sentences, then words."""
    pieces: list[str] = []
    for paragraph in (p.strip() for p in _PARAGRAPHS.split(text)):
        if not paragraph:
            continue
        if len(paragraph) <= limit:
            pieces.append(paragraph)
            continue
        for sentence in (s.strip() for s in _SENTENCES.split(paragraph)):
            if len(sentence) <= limit:
                pieces.append(sentence)
                continue
            words, current = sentence.split(), ""
            for word in words:
                if current and len(current) + 1 + len(word) > limit:
                    pieces.append(current)
                    current = word
                else:
                    current = f"{current} {word}".strip()
            if current:
                pieces.append(current[:limit])
    return pieces


def chunk_text(text: str, size: int = CHUNK_CHARS, overlap: int = OVERLAP_CHARS) -> list[str]:
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, size):
        candidate = f"{current}\n\n{piece}" if current else piece
        if len(candidate) <= size:
            current = candidate
            continue
        chunks.append(current)
        # Start the next chunk with the end of this one (whole words only).
        tail = current[-overlap:] if overlap else ""
        tail = tail[tail.find(" ") + 1:] if " " in tail else tail
        current = f"{tail}\n\n{piece}" if tail and len(tail) + 2 + len(piece) <= size else piece
    if current:
        chunks.append(current)
    return chunks
