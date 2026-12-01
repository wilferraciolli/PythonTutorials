"""
What may be uploaded, recognised by the file's first bytes, never by the
name or the browser's Content-Type (both are whatever the client says).
"""
from enum import Enum
from typing import Optional

MAX_UPLOAD_BYTES = 8 * 1024 * 1024


class MediaStatus(str, Enum):
    ACTIVE = "ACTIVE"
    REMOVED = "REMOVED"  # taken down by an admin


class MediaKind(str, Enum):
    IMAGE = "IMAGE"          # still picture
    ANIMATION = "ANIMATION"  # animated GIF / WebP, or a short muted video loop


def sniff_content_type(data: bytes) -> Optional[str]:
    """The real type of an upload from its magic bytes, or None if we don't accept it."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[4:8] == b"ftyp":
        return "video/mp4"
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return "video/webm"
    return None


def classify(data: bytes, content_type: str) -> MediaKind:
    if content_type.startswith("video/"):
        return MediaKind.ANIMATION
    if content_type == "image/gif":
        # More than one image descriptor after the header means more than one frame.
        return MediaKind.ANIMATION if data.count(b"\x00\x2c") > 1 or b"NETSCAPE2.0" in data else MediaKind.IMAGE
    if content_type == "image/webp":
        return MediaKind.ANIMATION if b"ANIM" in data[:256] else MediaKind.IMAGE
    return MediaKind.IMAGE


def extension(content_type: str) -> str:
    return {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/gif": "gif",
        "image/webp": "webp",
        "video/mp4": "mp4",
        "video/webm": "webm",
    }[content_type]
