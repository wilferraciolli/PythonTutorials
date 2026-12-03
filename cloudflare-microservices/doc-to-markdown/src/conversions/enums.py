from enum import Enum


class Converter(str, Enum):
    """
    Who turns the file into Markdown:

    - CLOUDFLARE: Workers AI `toMarkdown` (PDF, Office, images, HTML, CSV).
      Free for documents; images use Neurons. The AI binding inside a Worker,
      the REST API elsewhere.
    - BASIC: pure Python in this service, for text formats only (txt, md,
      csv, html, json). Needs no account, so it works offline.
    """
    CLOUDFLARE = "CLOUDFLARE"
    BASIC = "BASIC"


class ConversionStatus(str, Enum):
    CONVERTED = "CONVERTED"
    FAILED = "FAILED"
