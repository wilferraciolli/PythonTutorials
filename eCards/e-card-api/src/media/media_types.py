"""
What may be uploaded, recognised by the file's first bytes, never by the
name or the browser's Content-Type (both are whatever the client says).

Pictures and animations go on the card's faces; audio (a recorded or
uploaded voice message, or a song) plays when the card opens.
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
    AUDIO = "AUDIO"          # a voice message or song


class UploadPurpose(str, Enum):
    PICTURE = "PICTURE"  # for the card's faces
    AUDIO = "AUDIO"      # for the card's sound


PICTURE_TYPES = ("image/jpeg", "image/png", "image/gif", "image/webp", "video/mp4", "video/webm")
AUDIO_TYPES = ("audio/mpeg", "audio/ogg", "audio/wav", "audio/webm", "audio/mp4")


def sniff_content_type(data: bytes, purpose: UploadPurpose = UploadPurpose.PICTURE) -> Optional[str]:
    """The real type of an upload from its magic bytes, or None if we don't accept it for this purpose."""
    if purpose is UploadPurpose.AUDIO:
        return _sniff_audio(data)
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


def _sniff_audio(data: bytes) -> Optional[str]:
    # MP3: an ID3 tag, or straight into an MPEG audio frame (11 sync bits).
    if data.startswith(b"ID3") or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0):
        return "audio/mpeg"
    if data.startswith(b"OggS"):
        return "audio/ogg"
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "audio/wav"
    # What browsers record with MediaRecorder: WebM/Opus (Chrome, Firefox) or MP4/AAC (Safari).
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return "audio/webm"
    if data[4:8] == b"ftyp":
        return "audio/mp4"
    return None


def classify(data: bytes, content_type: str) -> MediaKind:
    if content_type.startswith("audio/"):
        return MediaKind.AUDIO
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
        "audio/mpeg": "mp3",
        "audio/ogg": "ogg",
        "audio/wav": "wav",
        "audio/webm": "weba",
        "audio/mp4": "m4a",
    }[content_type]
