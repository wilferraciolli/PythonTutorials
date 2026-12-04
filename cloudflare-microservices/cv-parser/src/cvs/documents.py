"""
Getting text out of an uploaded CV without the OCR service where possible.

- DOCX (most CVs that aren't PDFs) is a zip of XML: read here with the
  standard library, which also runs in Pyodide. Headers are included, because
  CV templates often put the name and contact details there, and text boxes
  are read once (Word stores a fallback copy of each).
- Plain text and Markdown are decoded.
- Old binary .doc, .odt, .rtf and .pages are refused with a hint.
- Everything else (PDF, images) goes to the OCR service.
"""
import io
import re
import zipfile
from enum import Enum
from xml.etree import ElementTree

from wiltech_labs_core import InvalidInputError

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
MAX_XML_BYTES = 20 * 1024 * 1024

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
PARAGRAPH, TEXT, TAB, BREAKS = f"{W}p", f"{W}t", f"{W}tab", (f"{W}br", f"{W}cr")


class Route(str, Enum):
    DOCX = "DOCX"
    TEXT = "TEXT"
    OCR = "OCR"


UNSUPPORTED = {"doc", "odt", "rtf", "pages", "wps"}
TEXT_EXTENSIONS = {"txt", "md", "markdown"}


def route(name: str, mime_type: str) -> Route:
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension in UNSUPPORTED:
        raise InvalidInputError(f".{extension} files can't be read; save the CV as DOCX or PDF.")
    if extension == "docx" or mime_type == DOCX_MIME:
        return Route.DOCX
    if extension in TEXT_EXTENSIONS or mime_type.startswith("text/"):
        return Route.TEXT
    return Route.OCR


def plain_text(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp1252", errors="replace")


def _paragraphs(node, found: list) -> None:
    for child in node:
        if child.tag == FALLBACK:  # the same text box again, for old Word versions
            continue
        if child.tag == PARAGRAPH:
            found.append(child)
        _paragraphs(child, found)


def _paragraph_text(paragraph) -> str:
    parts: list[str] = []

    def walk(node) -> None:
        for child in node:
            if child.tag in (PARAGRAPH, FALLBACK):  # a nested paragraph is read on its own
                continue
            if child.tag == TEXT:
                parts.append(child.text or "")
            elif child.tag == TAB:
                parts.append("\t")
            elif child.tag in BREAKS:
                parts.append("\n")
            walk(child)

    walk(paragraph)
    return "".join(parts).strip()


def _part_text(xml: bytes) -> list[str]:
    if b"<!DOCTYPE" in xml[:2048].upper():
        raise InvalidInputError("This DOCX file contains a DTD, which isn't allowed.")
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError as exc:
        raise InvalidInputError("This DOCX file is damaged.") from exc
    found: list = []
    _paragraphs(root, found)
    return [line for line in (_paragraph_text(p) for p in found) if line]


def docx_text(content: bytes) -> str:
    try:
        archive = zipfile.ZipFile(io.BytesIO(content))
    except zipfile.BadZipFile as exc:
        raise InvalidInputError("This isn't a valid DOCX file.") from exc
    with archive:
        names = archive.namelist()
        if "word/document.xml" not in names:
            raise InvalidInputError("This isn't a valid DOCX file (no word/document.xml).")
        headers = sorted(n for n in names if re.fullmatch(r"word/header\d*\.xml", n))
        lines: list[str] = []
        for part in headers + ["word/document.xml"]:
            info = archive.getinfo(part)
            if info.file_size > MAX_XML_BYTES:
                raise InvalidInputError("This DOCX file is too large to read.")
            for line in _part_text(archive.read(info)):
                if part.startswith("word/header") and line in lines:
                    continue  # the same header on every section
                lines.append(line)
    return "\n".join(lines)
