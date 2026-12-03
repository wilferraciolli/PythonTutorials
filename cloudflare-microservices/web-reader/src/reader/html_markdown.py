"""
HTML -> Markdown of the page's main content, standard library only (copied
from doc-to-markdown's BASIC converter and adapted for web pages): navigation,
headers, footers, asides, forms and scripts are dropped, and when the page has
a <main> or <article> only that is kept. Relative links become absolute.
"""
import re
from html.parser import HTMLParser
from urllib.parse import urljoin

_BLOCK_GAP = re.compile(r"\n{3,}")
_LIST_ITEM = re.compile(r"^ *(?:- |\d+\. )")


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


class _HtmlToMarkdown(HTMLParser):
    """Headings, paragraphs, lists, links, emphasis, code and tables. Scripts and styles are dropped."""

    _SKIP = {"script", "style", "noscript", "head", "template", "svg", "nav", "header", "footer", "aside", "form",
             "iframe", "button", "dialog"}
    _BLOCKS = {"p", "div", "section", "article", "header", "footer", "main", "aside", "nav", "blockquote",
               "figure", "figcaption", "form"}

    def __init__(self, base_url: str = "", root: str | None = None) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.root = root            # "main" or "article": only output inside it
        self.root_depth = 0
        self.out: list[str] = []
        self.skip_depth = 0
        self.lists: list[list] = []  # [kind, counter]
        self.href: list[str | None] = []
        self.pre = False
        self.table: list[list[str]] | None = None
        self.cell: list[str] | None = None

    def _write(self, text: str) -> None:
        if self.root and not self.root_depth:
            return
        if self.cell is not None:
            self.cell.append(text)
        else:
            self.out.append(text)

    def _absolute(self, url: str | None) -> str | None:
        if not url or url.startswith("#") or url.lower().startswith(("javascript:", "data:")):
            return None
        return urljoin(self.base_url, url) if self.base_url else url

    def handle_starttag(self, tag, attrs):
        if self.root and tag == self.root and not self.skip_depth:
            self.root_depth += 1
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
            self.href.append(self._absolute(attrs.get("href")))
            self._write("[")
        elif tag == "img":
            src = self._absolute(attrs.get("src"))
            if src:
                self._write(f"![{attrs.get('alt') or ''}]({src})")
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
            self._write("\n\n" + markdown_table(rows) + "\n\n")
        if self.root and tag == self.root and self.root_depth:
            self.root_depth -= 1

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


def html_to_markdown(html: str, base_url: str = "") -> str:
    """The main content as Markdown: <main> if the page has one, else <article>, else the whole body."""
    root = "main" if re.search(r"<main[\s>]", html, re.I) else "article" if re.search(r"<article[\s>]", html, re.I) else None
    parser = _HtmlToMarkdown(base_url, root)
    parser.feed(html)
    parser.close()
    return parser.markdown()
