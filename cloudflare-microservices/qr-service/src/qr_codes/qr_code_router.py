from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from core.images import image_response
from qr_codes.qr_code_service import QrCodeService
from qr_codes.schemas import (
    QrCodeRequest,
    QrCodeTemplateResponse,
    VCardQrCodeRequest,
    WifiQrCodeRequest,
)

router = APIRouter(prefix="/qr-codes", tags=["qr codes"])

# Every endpoint is a GET with its options in the query string, so the URL
# itself is the image: <img src="https://qr.example.com/api/qr-codes?data=hello">
IMAGE_RESPONSES = {200: {"content": {"image/svg+xml": {}, "image/png": {}}, "description": "The QR code image"}}


def get_qr_code_service() -> QrCodeService:
    return QrCodeService()


@router.get("", response_class=Response, responses=IMAGE_RESPONSES)
async def get_qr_code(
        request: Annotated[QrCodeRequest, Query()],
        service: QrCodeService = Depends(get_qr_code_service),
) -> Response:
    """A QR code for any text or URL."""
    return image_response(service.render_text(request), request.download)


@router.get("/template")
async def get_qr_code_template(
        service: QrCodeService = Depends(get_qr_code_service),
) -> QrCodeTemplateResponse:
    """Defaults, allowed values and limits for building a QR code form."""
    return service.build_template_response()


@router.get("/wifi", response_class=Response, responses=IMAGE_RESPONSES)
async def get_wifi_qr_code(
        request: Annotated[WifiQrCodeRequest, Query()],
        service: QrCodeService = Depends(get_qr_code_service),
) -> Response:
    """A QR code that joins a Wi-Fi network when scanned."""
    return image_response(service.render_wifi(request), request.download)


@router.get("/vcard", response_class=Response, responses=IMAGE_RESPONSES)
async def get_vcard_qr_code(
        request: Annotated[VCardQrCodeRequest, Query()],
        service: QrCodeService = Depends(get_qr_code_service),
) -> Response:
    """A QR code that saves a contact (vCard) when scanned."""
    return image_response(service.render_vcard(request), request.download)
