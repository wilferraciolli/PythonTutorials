from typing import Annotated, Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, BlankAsNone, FieldMetadata

from core.images import HexColour
from qr_codes.constants import (
    BORDER_DEFAULT,
    BORDER_MAX,
    BORDER_MIN,
    MAX_QR_DATA_LENGTH,
    MAX_SSID_LENGTH,
    SCALE_DEFAULT,
    SCALE_MAX,
    SCALE_MIN,
)
from qr_codes.enums import ErrorCorrection, QrImageFormat, WifiSecurity

# An optional text field where an empty value (?email=) means "not given".
# The length limit sits on the inner `str`, so it is skipped once "" became None.
OptionalText = Annotated[Optional[Annotated[str, Field(max_length=200)]], BlankAsNone]


class QrCodeStyleRequest(BaseModel):
    """How the code looks. Shared by every QR endpoint's query string."""
    format: QrImageFormat = QrImageFormat.SVG
    scale: int = Field(SCALE_DEFAULT, ge=SCALE_MIN, le=SCALE_MAX, description="Pixels per module")
    border: int = Field(BORDER_DEFAULT, ge=BORDER_MIN, le=BORDER_MAX, description="Quiet zone, in modules")
    error: ErrorCorrection = ErrorCorrection.M
    dark: HexColour = "000000"
    light: HexColour = "ffffff"
    transparent: bool = Field(False, description="Leave the background transparent (ignores `light`)")
    download: bool = Field(False, description="Send as an attachment instead of inline")


class QrCodeRequest(QrCodeStyleRequest):
    """`GET /qr-codes`: any text or URL."""
    data: str = Field(min_length=1, max_length=MAX_QR_DATA_LENGTH)


class WifiQrCodeRequest(QrCodeStyleRequest):
    """`GET /qr-codes/wifi`: scanning it joins the network."""
    ssid: str = Field(min_length=1, max_length=MAX_SSID_LENGTH)
    password: OptionalText = None
    security: WifiSecurity = WifiSecurity.WPA
    hidden: bool = False


class VCardQrCodeRequest(QrCodeStyleRequest):
    """`GET /qr-codes/vcard`: scanning it offers to save the contact."""
    first_name: str = Field(min_length=1, max_length=100)
    last_name: OptionalText = None
    display_name: OptionalText = None
    email: OptionalText = None
    phone: OptionalText = None
    org: OptionalText = None
    title: OptionalText = None
    url: OptionalText = None
    street: OptionalText = None
    city: OptionalText = None
    region: OptionalText = None
    zipcode: OptionalText = None
    country: OptionalText = None


class QrCodeTemplateMetadata(BaseModel):
    data: FieldMetadata
    format: FieldMetadata
    scale: FieldMetadata
    border: FieldMetadata
    error: FieldMetadata


# `_data.qrCode` is the request itself with its defaults, so a form starts
# from exactly the shape it will send.
QrCodeTemplateResponse = ApiResponse[QrCodeRequest, QrCodeTemplateMetadata]
