"""
A pure-Python converter for text formats, so the service works with no
Cloudflare account (local development, tests, sensitive files). Standard
library only: it must stay well inside a Worker's 10 ms CPU budget for
ordinary documents.
"""
import csv
import io
import json
import re
from html.parser import HTMLParser
from typing import Sequence

from conversions.converters.base import ConvertedFile, SourceFile
from conversions.enums import Converter
from conversions.formats import format_for

_BLOCK_GAP = re.compile(r"\n{3,}")
_LIST_ITEM = re.compile(r"^ *(?:- |\d+\. )")


def _decode(content: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("latin-1")


def _cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def markdown_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    width = max(len(row) for row in rows)
    rows = [row + [""] * (width - len(row)) for row in rows]
    lines = ["| " + " | ".join(_cell(value) for value in rows[0]) + " |", "|" + " --- |" * width]
    lines += ["| " + " | ".join(_cell(value) for value in row) + " |" for row in rows[1:]]
    return "\n".join(lines)


def csv_to_markdown(text: str) -> str:
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    return markdown_table([row for row in csv.reader(io.StringIO(text), dialect) if row])


class _HtmlToMarkdown(HTMLParser):
    """Headings, paragraphs, lists, links, emphasis, code and tables. Scripts and styles are dropped."""

    _SKIP = {"script", "style", "noscript", "head", "template", "svg"}
    _BLOCKS = {"p", "div", "section", "article", "header", "footer", "main", "aside", "nav", "blockquote",
               "figure", "figcaption", "form"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip_depth = 0
        self.lists: list[list] = []  # [kind, counter]
        self.href: list[str | None] = []
        self.pre = False
        self.table: list[list[str]] | None = None
        self.cell: list[str] | None = None

    def _write(self, text: str) -> None:
        if self.cell is not None:
            self.cell.append(text)
        else:
            self.out.append(text)

    def handle_starttag(self, tag, attrs):
        if tag in self._SKIP:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        attrs = dict(attrs)
        if re.fullmatch(r"h[1-6]", tag):
            self._write("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in self._BLOCKS:
            self._write("\n\n")
        elif tag == "br":
            self._write("  \n")
        elif tag == "hr":
            self._write("\n\n---\n\n")
        elif tag in ("ul", "ol"):
            self.lists.append([tag, 0])
            self._write("\n")
        elif tag == "li":
            indent = "  " * max(len(self.lists) - 1, 0)
            if self.lists and self.lists[-1][0] == "ol":
                self.lists[-1][1] += 1
                self._write(f"\n{indent}{self.lists[-1][1]}. ")
            else:
                self._write(f"\n{indent}- ")
        elif tag in ("strong", "b"):
            self._write("**")
        elif tag in ("em", "i"):
            self._write("*")
        elif tag == "code" and not self.pre:
            self._write("`")
        elif tag == "pre":
            self.pre = True
            self._write("\n\n```\n")
        elif tag == "a":
            self.href.append(attrs.get("href"))
            self._write("[")
        elif tag == "img":
            self._write(f"![{attrs.get('alt') or ''}]({attrs.get('src') or ''})")
        elif tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.table.append([])
        elif tag in ("td", "th") and self.table is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in self._SKIP:
            self.skip_depth = max(self.skip_depth - 1, 0)
            return
        if self.skip_depth:
            return
        if re.fullmatch(r"h[1-6]", tag) or tag in self._BLOCKS:
            self._write("\n\n")
        elif tag in ("ul", "ol"):
            if self.lists:
                self.lists.pop()
            self._write("\n\n")
        elif tag in ("strong", "b"):
            self._write("**")
        elif tag in ("em", "i"):
            self._write("*")
        elif tag == "code" and not self.pre:
            self._write("`")
        elif tag == "pre":
            self.pre = False
            self._write("\n```\n\n")
        elif tag == "a":
            href = self.href.pop() if self.href else None
            self._write(f"]({href})" if href else "]")
        elif tag in ("td", "th") and self.cell is not None and self.table:
            self.table[-1].append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "table" and self.table is not None:
            rows = [row for row in self.table if row]
            self.table = None
            self.out.append("\n\n" + markdown_table(rows) + "\n\n")

    def handle_data(self, data):
        if self.skip_depth:
            return
        self._write(data if self.pre else re.sub(r"\s+", " ", data))

    def markdown(self) -> str:
        lines, in_code = [], False
        for line in "".join(self.out).split("\n"):
            if line.strip() == "```":
                in_code = not in_code
                lines.append("```")
            elif in_code:
                lines.append(line)  # code keeps its indentation
            elif _LIST_ITEM.match(line):
                lines.append(line.rstrip())  # nested list indentation is meaningful
            else:
                hard_break = line.endswith("  ") and line.strip()
                lines.append(line.strip() + ("  " if hard_break else ""))
        return _BLOCK_GAP.sub("\n\n", "\n".join(lines)).strip()


def html_to_markdown(html: str) -> str:
    parser = _HtmlToMarkdown()
    parser.feed(html)
    parser.close()
    return parser.markdown()


class BasicConverter:
    kind = Converter.BASIC

    async def convert(self, files: Sequence[SourceFile]) -> list[ConvertedFile]:
        return [self._convert_one(source) for source in files]

    @staticmethod
    def _convert_one(source: SourceFile) -> ConvertedFile:
        found = format_for(source.name)
        extension = found.extension if found else ""
        text = _decode(source.content)
        if extension in ("txt", "md"):
            markdown = text.strip()
        elif extension == "csv":
            markdown = csv_to_markdown(text)
        elif extension in ("html", "htm"):
            markdown = html_to_markdown(text)
        elif extension == "json":
            try:
                markdown = "```json\n" + json.dumps(json.loads(text), indent=2, ensure_ascii=False) + "\n```"
            except json.JSONDecodeError as exc:
                return ConvertedFile(name=source.name, error=f"Not valid JSON: {exc.msg} (line {exc.lineno})")
        else:
            return ConvertedFile(name=source.name, error="The BASIC converter only reads txt, md, csv, html and json")
        return ConvertedFile(name=source.name, markdown=markdown)
