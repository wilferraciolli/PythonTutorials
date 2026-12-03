from dataclasses import dataclass
from typing import Annotated

from fastapi import Response
from pydantic import Field

SVG_MEDIA_TYPE = "image/svg+xml"
PNG_MEDIA_TYPE = "image/png"

# A colour as six hex digits, without the `#` (a raw `#` in a query string
# starts the URL fragment and never reaches the server).
HexColour = Annotated[str, Field(pattern=r"^[0-9a-fA-F]{6}$", examples=["000000"])]

# The same input always produces the same image, so browsers and Cloudflare's
# cache can keep it for a year.
IMMUTABLE_CACHE = "public, max-age=31536000, immutable"


@dataclass(frozen=True)
class RenderedImage:
    """An image built by a service: its bytes, media type and a suggested file name."""
    content: bytes
    media_type: str
    filename: str


def image_response(image: RenderedImage, download: bool = False) -> Response:
    """
    Return the image itself, not the JSON envelope, so the URL can go straight
    into an `<img src>`. `download=True` makes the browser save it instead.
    """
    disposition = "attachment" if download else "inline"
    return Response(
        content=image.content,
        media_type=image.media_type,
        headers={
            "Cache-Control": IMMUTABLE_CACHE,
            "Content-Disposition": f'{disposition}; filename="{image.filename}"',
        },
    )
