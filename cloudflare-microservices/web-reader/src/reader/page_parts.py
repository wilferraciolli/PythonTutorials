"""Metadata and links from a page's HTML (standard library only)."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Optional
from urllib.parse import urldefrag, urljoin, urlsplit


@dataclass
class PageMetadata:
    title: Optional[str] = None
    description: Optional[str] = None
    canonical_url: Optional[str] = None
    language: Optional[str] = None
    site_name: Optional[str] = None
    image: Optional[str] = None
    author: Optional[str] = None
    published: Optional[str] = None
    type: Optional[str] = None
    favicon: Optional[str] = None
    open_graph: dict[str, str] = field(default_factory=dict)


@dataclass
class PageLink:
    url: str
    text: str
    internal: bool


class _Collector(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.meta = PageMetadata()
        self.links: list[PageLink] = []
        self._in_title = False
        self._title: list[str] = []
        self._anchor: Optional[str] = None
        self._anchor_text: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = {name: (value or "") for name, value in attrs}
        if tag == "html" and a.get("lang"):
            self.meta.language = a["lang"]
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            content = a.get("content", "").strip()
            if not key or not content:
                return
            if key.startswith(("og:", "twitter:", "article:")):
                self.meta.open_graph.setdefault(key, content)
            if key == "description" or (key == "og:description" and not self.meta.description):
                self.meta.description = content
            elif key == "author":
                self.meta.author = content
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel and a.get("href"):
                self.meta.canonical_url = urljoin(self.base_url, a["href"])
            elif "icon" in rel and a.get("href") and not self.meta.favicon:
                self.meta.favicon = urljoin(self.base_url, a["href"])
        elif tag == "a" and a.get("href"):
            href = a["href"].strip()
            if not href.lower().startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
                self._anchor, self._anchor_text = urldefrag(urljoin(self.base_url, href))[0], []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._anchor:
            host = urlsplit(self.base_url).hostname
            self.links.append(PageLink(self._anchor, " ".join("".join(self._anchor_text).split())[:200],
                                       urlsplit(self._anchor).hostname == host))
            self._anchor = None

    def handle_data(self, data):
        if self._in_title:
            self._title.append(data)
        if self._anchor:
            self._anchor_text.append(data)


def extract(html: str, base_url: str) -> tuple[PageMetadata, list[PageLink]]:
    collector = _Collector(base_url)
    collector.feed(html)
    collector.close()
    meta = collector.meta
    og = meta.open_graph
    meta.title = og.get("og:title") or " ".join("".join(collector._title).split()) or None
    meta.site_name = og.get("og:site_name")
    meta.image = urljoin(base_url, og["og:image"]) if og.get("og:image") else None
    meta.type = og.get("og:type")
    meta.published = og.get("article:published_time")
    meta.author = meta.author or og.get("article:author")
    meta.favicon = meta.favicon or urljoin(base_url, "/favicon.ico")
    # Each URL once, http(s) only.
    seen, links = set(), []
    for link in collector.links:
        if link.url not in seen and link.url.startswith(("http://", "https://")):
            seen.add(link.url)
            links.append(link)
    return meta, links
