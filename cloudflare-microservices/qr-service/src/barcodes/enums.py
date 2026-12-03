from enum import Enum


class BarcodeType(str, Enum):
    """
    The symbologies offered, named as python-barcode names them. Lowercase so
    they read naturally in a URL (`type=ean13`).
    """
    CODE128 = "code128"     # any ASCII text: shipping labels, asset tags
    CODE39 = "code39"       # A-Z, 0-9 and a few symbols
    EAN13 = "ean13"         # retail products (12 digits + check digit)
    EAN8 = "ean8"           # small retail products (7 digits + check digit)
    EAN14 = "ean14"         # trade units / cartons
    UPCA = "upca"           # North American retail (11 digits + check digit)
    ISBN13 = "isbn13"       # books
    ISBN10 = "isbn10"
    ISSN = "issn"           # periodicals
    ITF = "itf"             # Interleaved 2 of 5, even number of digits
    CODABAR = "codabar"     # libraries, blood banks
    GS1_128 = "gs1_128"     # GS1 application identifiers
