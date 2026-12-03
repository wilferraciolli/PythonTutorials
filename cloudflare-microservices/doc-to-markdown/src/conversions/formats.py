"""
What each converter can read, by file extension. Cloudflare's list comes from
the Workers AI Markdown Conversion docs (check it when adding formats).
"""
from dataclasses import dataclass

from conversions.enums import Converter


@dataclass(frozen=True)
class Format:
    extension: str
    mime_type: str
    converters: frozenset[Converter]
    note: str = ""


_CF = frozenset({Converter.CLOUDFLARE})
_BOTH = frozenset({Converter.CLOUDFLARE, Converter.BASIC})
_BASIC = frozenset({Converter.BASIC})
_IMAGE_NOTE = "Described by Workers AI vision models, which count against the free Neuron allowance"

FORMATS: dict[str, Format] = {f.extension: f for f in [
    Format("pdf", "application/pdf", _CF, "Text layer only; a scan without text needs the OCR service"),
    Format("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", _CF),
    Format("odt", "application/vnd.oasis.opendocument.text", _CF),
    Format("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", _CF),
    Format("xlsm", "application/vnd.ms-excel.sheet.macroenabled.12", _CF),
    Format("xlsb", "application/vnd.ms-excel.sheet.binary.macroenabled.12", _CF),
    Format("xls", "application/vnd.ms-excel", _CF),
    Format("et", "application/vnd.ms-excel", _CF),
    Format("ods", "application/vnd.oasis.opendocument.spreadsheet", _CF),
    Format("numbers", "application/vnd.apple.numbers", _CF),
    Format("xml", "application/xml", _CF),
    Format("jpg", "image/jpeg", _CF, _IMAGE_NOTE),
    Format("jpeg", "image/jpeg", _CF, _IMAGE_NOTE),
    Format("png", "image/png", _CF, _IMAGE_NOTE),
    Format("webp", "image/webp", _CF, _IMAGE_NOTE),
    Format("svg", "image/svg+xml", _CF, _IMAGE_NOTE),
    Format("gif", "image/gif", _CF, _IMAGE_NOTE + " (first frame only)"),
    Format("bmp", "image/bmp", _CF, _IMAGE_NOTE),
    Format("html", "text/html", _BOTH),
    Format("htm", "text/html", _BOTH),
    Format("csv", "text/csv", _BOTH),
    Format("txt", "text/plain", _BASIC),
    Format("md", "text/markdown", _BASIC),
    Format("json", "application/json", _BASIC),
]}


def format_for(filename: str) -> Format | None:
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return FORMATS.get(extension)
