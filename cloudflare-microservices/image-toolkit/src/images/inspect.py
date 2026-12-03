"""
Pure-Python image facts, reading only file headers (no decoding, so a few
microseconds even in a Worker): the format and pixel size of PNG, JPEG, GIF
and WebP, and JPEG metadata stripping without re-encoding.
"""
import struct
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ImageInfo:
    format: str          # png, jpeg, gif, webp
    content_type: str
    width: Optional[int]
    height: Optional[int]


def inspect(data: bytes) -> Optional[ImageInfo]:
    """None when the bytes aren't a PNG, JPEG, GIF or WebP image."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
        return ImageInfo("png", "image/png", width, height)
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        width, height = struct.unpack("<HH", data[6:10])
        return ImageInfo("gif", "image/gif", width, height)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ImageInfo("webp", "image/webp", *_webp_size(data))
    if data[:2] == b"\xff\xd8":
        return ImageInfo("jpeg", "image/jpeg", *_jpeg_size(data))
    return None


def _webp_size(data: bytes) -> tuple[Optional[int], Optional[int]]:
    chunk = data[12:16]
    try:
        if chunk == b"VP8 ":
            width, height = struct.unpack("<HH", data[26:30])
            return width & 0x3FFF, height & 0x3FFF
        if chunk == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8X":
            return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    except struct.error:
        pass
    return None, None


def _jpeg_size(data: bytes) -> tuple[Optional[int], Optional[int]]:
    index = 2
    while index + 4 <= len(data):
        if data[index] != 0xFF:
            return None, None
        marker = data[index + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:  # markers without a length
            index += 2
            continue
        length = struct.unpack(">H", data[index + 2:index + 4])[0]
        # SOF0..SOF15 (except DHT C4, JPG C8, DAC CC) carry the size.
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC) and index + 9 <= len(data):
            height, width = struct.unpack(">HH", data[index + 5:index + 9])
            return width, height
        index += 2 + length
    return None, None


# APP1 (EXIF/XMP, where GPS lives), APP13 (Photoshop/IPTC) and COM (comments).
_STRIPPED = {0xE1, 0xED, 0xFE}


def strip_jpeg_metadata(data: bytes) -> bytes:
    """
    The same JPEG without EXIF/XMP/IPTC/comment segments: no GPS position,
    camera serial or timestamps. Pixel data is copied unchanged, so there is
    no quality loss. Anything that isn't a well-formed JPEG is returned as is.
    """
    if data[:2] != b"\xff\xd8":
        return data
    out, index = bytearray(b"\xff\xd8"), 2
    while index + 4 <= len(data):
        if data[index] != 0xFF:
            return data
        marker = data[index + 1]
        if marker == 0xDA:  # start of scan: the image data follows; copy the rest
            out += data[index:]
            return bytes(out)
        length = struct.unpack(">H", data[index + 2:index + 4])[0]
        segment = data[index:index + 2 + length]
        if marker not in _STRIPPED:
            out += segment
        index += 2 + length
    return data
