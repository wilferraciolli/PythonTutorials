import io

import segno
from segno import helpers
from wiltech_labs_core import InvalidInputError
from wiltech_labs_rest import API_PREFIX, FieldMetadata, Link, choice_field

from core.images import PNG_MEDIA_TYPE, SVG_MEDIA_TYPE, RenderedImage
from qr_codes.constants import (
    BORDER_DEFAULT,
    BORDER_MAX,
    BORDER_MIN,
    LINK_QR_CODE,
    LINK_QR_CODE_TEMPLATE,
    LINK_VCARD_QR_CODE,
    LINK_WIFI_QR_CODE,
    MAX_QR_DATA_LENGTH,
    QR_CODE_DATA_NAME,
    SCALE_DEFAULT,
    SCALE_MAX,
    SCALE_MIN,
)
from qr_codes.enums import ErrorCorrection, QrImageFormat, WifiSecurity
from qr_codes.schemas import (
    QrCodeRequest,
    QrCodeStyleRequest,
    QrCodeTemplateMetadata,
    QrCodeTemplateResponse,
    VCardQrCodeRequest,
    WifiQrCodeRequest,
)

QR_CODES_URL = f"{API_PREFIX}/qr-codes"

# segno's name for an open network.
_SEGNO_SECURITY = {WifiSecurity.WPA: "WPA", WifiSecurity.WEP: "WEP", WifiSecurity.NONE: "nopass"}


class QrCodeService:
    """
    Turns a request into QR text (plain, Wi-Fi or vCard) and renders it with
    segno, a pure-Python encoder, so it runs unchanged on Cloudflare Workers.
    """

    def render_text(self, request: QrCodeRequest) -> RenderedImage:
        return self._render(request.data, request, "qr-code")

    def render_wifi(self, request: WifiQrCodeRequest) -> RenderedImage:
        if request.security == WifiSecurity.NONE and request.password:
            raise InvalidInputError("An open network (security=NONE) has no password.")
        if request.security != WifiSecurity.NONE and not request.password:
            raise InvalidInputError(f"A {request.security.value} network needs a password.")

        text = helpers.make_wifi_data(
            ssid=request.ssid,
            password=request.password,
            security=_SEGNO_SECURITY[request.security],
            hidden=request.hidden,
        )
        return self._render(text, request, "wifi")

    def render_vcard(self, request: VCardQrCodeRequest) -> RenderedImage:
        # vCard's N field is "Last;First"; FN is the name shown to people.
        name = f"{request.last_name or ''};{request.first_name}"
        display_name = request.display_name or " ".join(
            part for part in (request.first_name, request.last_name) if part
        )
        text = helpers.make_vcard_data(
            name=name,
            displayname=display_name,
            email=request.email,
            phone=request.phone,
            org=request.org,
            title=request.title,
            url=request.url,
            street=request.street,
            city=request.city,
            region=request.region,
            zipcode=request.zipcode,
            country=request.country,
        )
        return self._render(text, request, "contact")

    @staticmethod
    def _render(text: str, style: QrCodeStyleRequest, filename_stem: str) -> RenderedImage:
        try:
            qr = segno.make(text, error=style.error.value.lower(), micro=False)
        except segno.DataOverflowError as exc:
            raise InvalidInputError(
                f"Too much data for a QR code at error correction {style.error.value}. "
                "Shorten it, or use a lower level (L holds the most)."
            ) from exc

        buffer = io.BytesIO()
        options = {
            "scale": style.scale,
            "border": style.border,
            "dark": f"#{style.dark}",
            "light": None if style.transparent else f"#{style.light}",
        }
        if style.format == QrImageFormat.SVG:
            qr.save(buffer, kind="svg", xmldecl=False, **options)
            media_type = SVG_MEDIA_TYPE
        else:
            qr.save(buffer, kind="png", **options)
            media_type = PNG_MEDIA_TYPE

        return RenderedImage(
            content=buffer.getvalue(),
            media_type=media_type,
            filename=f"{filename_stem}.{style.format.value}",
        )

    def build_template_response(self) -> QrCodeTemplateResponse:
        # `data=""` is below its min_length, so build the template without
        # validation: it is the empty form, not a request to render.
        template = QrCodeRequest.model_construct(data="")
        return QrCodeTemplateResponse.of(
            QR_CODE_DATA_NAME,
            template,
            self.build_metadata(),
            meta_links=self.build_meta_links(),
        )

    @staticmethod
    def build_metadata() -> QrCodeTemplateMetadata:
        return QrCodeTemplateMetadata(
            data=FieldMetadata(mandatory=True, maxLength=MAX_QR_DATA_LENGTH),
            format=choice_field(QrImageFormat),
            scale=FieldMetadata(min=SCALE_MIN, max=SCALE_MAX, default=SCALE_DEFAULT),
            border=FieldMetadata(min=BORDER_MIN, max=BORDER_MAX, default=BORDER_DEFAULT),
            error=choice_field(ErrorCorrection),
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {
            LINK_QR_CODE: Link(href=QR_CODES_URL, method="GET"),
            LINK_WIFI_QR_CODE: Link(href=f"{QR_CODES_URL}/wifi", method="GET"),
            LINK_VCARD_QR_CODE: Link(href=f"{QR_CODES_URL}/vcard", method="GET"),
            LINK_QR_CODE_TEMPLATE: Link(href=f"{QR_CODES_URL}/template", method="GET"),
        }
