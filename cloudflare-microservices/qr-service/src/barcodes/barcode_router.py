from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from barcodes.barcode_service import BarcodeService
from barcodes.schemas import BarcodeRequest, BarcodeTemplateResponse
from core.images import SVG_MEDIA_TYPE, image_response

router = APIRouter(prefix="/barcodes", tags=["barcodes"])

IMAGE_RESPONSES = {200: {"content": {SVG_MEDIA_TYPE: {}}, "description": "The barcode image"}}


def get_barcode_service() -> BarcodeService:
    return BarcodeService()


@router.get("", response_class=Response, responses=IMAGE_RESPONSES)
async def get_barcode(
        request: Annotated[BarcodeRequest, Query()],
        service: BarcodeService = Depends(get_barcode_service),
) -> Response:
    """A 1D barcode (EAN, UPC, Code 128, ...) as SVG."""
    return image_response(service.render(request), request.download)


@router.get("/template")
async def get_barcode_template(
        service: BarcodeService = Depends(get_barcode_service),
) -> BarcodeTemplateResponse:
    """Defaults, allowed types and limits for building a barcode form."""
    return service.build_template_response()
