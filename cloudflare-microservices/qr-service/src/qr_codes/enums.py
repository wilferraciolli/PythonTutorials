from enum import Enum


class QrImageFormat(str, Enum):
    """Output format. Lowercase so it reads naturally in a URL (`format=svg`)."""
    SVG = "svg"
    PNG = "png"


class ErrorCorrection(str, Enum):
    """
    How much of the code can be damaged or covered and still scan:
    L ~7%, M ~15%, Q ~25%, H ~30%. Higher levels make a denser code.
    """
    L = "L"
    M = "M"
    Q = "Q"
    H = "H"


class WifiSecurity(str, Enum):
    WPA = "WPA"
    WEP = "WEP"
    NONE = "NONE"
