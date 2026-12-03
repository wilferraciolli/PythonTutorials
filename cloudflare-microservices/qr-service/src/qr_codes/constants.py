# Name of the `_data` block in the QR code template response.
QR_CODE_DATA_NAME = "qrCode"

# Link relation names in `_metaLinks`.
LINK_QR_CODE = "qrCode"
LINK_WIFI_QR_CODE = "wifiQrCode"
LINK_VCARD_QR_CODE = "vCardQrCode"
LINK_QR_CODE_TEMPLATE = "qrCodeTemplate"

# Largest payload a QR code can hold (version 40, error correction L, bytes).
# Higher error correction levels hold less; segno reports an overflow.
MAX_QR_DATA_LENGTH = 2953

SCALE_MIN, SCALE_MAX, SCALE_DEFAULT = 1, 50, 10
BORDER_MIN, BORDER_MAX, BORDER_DEFAULT = 0, 20, 4

# The maximum length of a Wi-Fi network name (802.11).
MAX_SSID_LENGTH = 32
