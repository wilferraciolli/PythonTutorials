import io

import barcode
from barcode.errors import BarcodeError
from barcode.writer import SVGWriter
from wiltech_labs_core import InvalidInputError
from wiltech_labs_rest import API_PREFIX, FieldMetadata, Link, choice_field

from barcodes.constants import (
    BARCODE_DATA_NAME,
    HEIGHT_DEFAULT,
    HEIGHT_MAX,
    HEIGHT_MIN,
    LINK_BARCODE,
    LINK_BARCODE_TEMPLATE,
    MAX_BARCODE_DATA_LENGTH,
)
from barcodes.enums import BarcodeType
from barcodes.schemas import BarcodeRequest, BarcodeTemplateMetadata, BarcodeTemplateResponse
from core.images import SVG_MEDIA_TYPE, RenderedImage

BARCODES_URL = f"{API_PREFIX}/barcodes"


class BarcodeService:
    """Renders 1D barcodes as SVG with python-barcode (pure Python)."""

    @staticmethod
    def render(request: BarcodeRequest) -> RenderedImage:
        try:
            code = barcode.get(request.type.value, request.data, writer=SVGWriter())
            buffer = io.BytesIO()
            code.write(buffer, options={
                "module_height": float(request.height),
                "write_text": request.show_text,
                "foreground": f"#{request.dark}",
                "background": f"#{request.light}",
            })
        except (BarcodeError, ValueError) as exc:
            # e.g. letters in an EAN-13, or the wrong number of digits.
            raise InvalidInputError(f"Not a valid {request.type.value} value: {exc}") from exc

        return RenderedImage(
            content=buffer.getvalue(),
            media_type=SVG_MEDIA_TYPE,
            filename=f"{request.type.value}.svg",
        )

    def build_template_response(self) -> BarcodeTemplateResponse:
        # `data=""` is below its min_length: this is the empty form, not a request.
        template = BarcodeRequest.model_construct(data="")
        return BarcodeTemplateResponse.of(
            BARCODE_DATA_NAME,
            template,
            self.build_metadata(),
            meta_links=self.build_meta_links(),
        )

    @staticmethod
    def build_metadata() -> BarcodeTemplateMetadata:
        return BarcodeTemplateMetadata(
            data=FieldMetadata(mandatory=True, maxLength=MAX_BARCODE_DATA_LENGTH),
            type=choice_field(BarcodeType),
            height=FieldMetadata(min=HEIGHT_MIN, max=HEIGHT_MAX, default=HEIGHT_DEFAULT),
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {
            LINK_BARCODE: Link(href=BARCODES_URL, method="GET"),
            LINK_BARCODE_TEMPLATE: Link(href=f"{BARCODES_URL}/template", method="GET"),
        }
