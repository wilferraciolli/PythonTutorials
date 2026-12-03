from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, FieldMetadata

from barcodes.constants import HEIGHT_DEFAULT, HEIGHT_MAX, HEIGHT_MIN, MAX_BARCODE_DATA_LENGTH
from barcodes.enums import BarcodeType
from core.images import HexColour


class BarcodeRequest(BaseModel):
    """`GET /barcodes`. The output is always SVG (PNG would need Pillow, which is too heavy for a Worker)."""
    data: str = Field(min_length=1, max_length=MAX_BARCODE_DATA_LENGTH)
    type: BarcodeType = BarcodeType.CODE128
    height: int = Field(HEIGHT_DEFAULT, ge=HEIGHT_MIN, le=HEIGHT_MAX, description="Bar height in mm")
    show_text: bool = Field(True, description="Print the value under the bars")
    dark: HexColour = "000000"
    light: HexColour = "ffffff"
    download: bool = Field(False, description="Send as an attachment instead of inline")


class BarcodeTemplateMetadata(BaseModel):
    data: FieldMetadata
    type: FieldMetadata
    height: FieldMetadata


BarcodeTemplateResponse = ApiResponse[BarcodeRequest, BarcodeTemplateMetadata]
