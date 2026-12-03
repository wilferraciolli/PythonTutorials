import io
from dataclasses import dataclass
from enum import StrEnum

import segno
from fastapi import Response

SVG_MEDIA_TYPE = "image/svg+xml"
PNG_MEDIA_TYPE = "image/png"

# Private: the endpoint needs an API key, and the image changes if
# SHORT_URL_BASE does, so shared caches must not keep it.
QR_CACHE = "private, max-age=86400"

QR_SCALE_DEFAULT, QR_SCALE_MAX = 10, 40
QR_BORDER_DEFAULT, QR_BORDER_MAX = 4, 20


class QrFormat(StrEnum):
    PNG = "png"
    SVG = "svg"


@dataclass(frozen=True)
class QrImage:
    content: bytes
    media_type: str
    filename: str


def render_qr(text: str, image_format: QrFormat, scale: int, border: int, filename_stem: str) -> QrImage:
    """
    A QR code for the short URL. Error correction M survives a scuffed print
    and keeps the code small. segno is pure Python, so it runs on Workers.
    """
    qr = segno.make(text, error="m", micro=False)
    buffer = io.BytesIO()
    if image_format == QrFormat.SVG:
        qr.save(buffer, kind="svg", xmldecl=False, scale=scale, border=border)
        media_type = SVG_MEDIA_TYPE
    else:
        qr.save(buffer, kind="png", scale=scale, border=border)
        media_type = PNG_MEDIA_TYPE
    return QrImage(buffer.getvalue(), media_type, f"{filename_stem}.{image_format.value}")


def qr_response(image: QrImage, download: bool) -> Response:
    """The image itself, not the JSON envelope. `download=True` makes the browser save it."""
    disposition = "attachment" if download else "inline"
    return Response(
        content=image.content,
        media_type=image.media_type,
        headers={
            "Cache-Control": QR_CACHE,
            "Content-Disposition": f'{disposition}; filename="{image.filename}"',
        },
    )
