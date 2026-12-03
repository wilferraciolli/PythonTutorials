"""
Feed text -> normalised items. feedparser (pure Python) reads every RSS and
Atom variant; JSON Feed (https://jsonfeed.org) is plain JSON and read here.
"""
import calendar
import html
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Optional
from urllib.parse import urljoin

import feedparser

SUMMARY_CHARS = 500
_TAGS = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")


@dataclass
class Item:
    id: str
    title: str
    url: Optional[str]
    summary: str
    author: Optional[str] = None
    published: Optional[datetime] = None
    image: Optional[str] = None
    tags: list[str] = field(default_factory=list)


@dataclass
class Feed:
    title: str
    site_url: Optional[str]
    description: Optional[str]
    format: str
    items: list[Item]


def plain_text(value: Optional[str], limit: int = SUMMARY_CHARS) -> str:
    """HTML or text -> a short plain-text summary, cut at a word."""
    text = _SPACE.sub(" ", html.unescape(_TAGS.sub(" ", value or ""))).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut + "…"


def _struct_to_datetime(value) -> Optional[datetime]:
    return datetime.fromtimestamp(calendar.timegm(value), tz=timezone.utc) if value else None


def _iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def is_json_feed(text: str) -> bool:
    return text.lstrip().startswith("{") and "jsonfeed.org/version" in text[:2000]


def parse_json_feed(text: str) -> Feed:
    data = json.loads(text)
    items = []
    for entry in data.get("items") or []:
        authors = entry.get("authors") or ([entry["author"]] if entry.get("author") else [])
        items.append(Item(
            id=str(entry.get("id") or entry.get("url") or entry.get("title") or ""),
            title=plain_text(entry.get("title"), 300) or "(untitled)",
            url=entry.get("url"),
            summary=plain_text(entry.get("summary") or entry.get("content_text") or entry.get("content_html")),
            author=(authors[0] or {}).get("name") if authors else None,
            published=_iso(entry.get("date_published") or entry.get("date_modified")),
            image=entry.get("image") or entry.get("banner_image"),
            tags=[str(tag) for tag in entry.get("tags") or []],
        ))
    return Feed(title=data.get("title") or "", site_url=data.get("home_page_url"),
                description=data.get("description"), format="json", items=items)


def parse_xml_feed(text: str) -> Optional[Feed]:
    """None when the text isn't a feed at all (e.g. an HTML page)."""
    parsed = feedparser.parse(text)
    if not parsed.get("version") and not parsed.entries:
        return None
    items = []
    for entry in parsed.entries:
        image = None
        for media in entry.get("media_thumbnail", []) + entry.get("media_content", []):
            if media.get("url"):
                image = media["url"]
                break
        if image is None:
            image = next((link.get("href") for link in entry.get("links", [])
                          if link.get("rel") == "enclosure" and str(link.get("type", "")).startswith("image/")), None)
        content = (entry.get("content") or [{}])[0].get("value")
        items.append(Item(
            id=str(entry.get("id") or entry.get("link") or entry.get("title") or ""),
            title=plain_text(entry.get("title"), 300) or "(untitled)",
            url=entry.get("link"),
            summary=plain_text(entry.get("summary") or content),
            author=entry.get("author"),
            published=_struct_to_datetime(entry.get("published_parsed") or entry.get("updated_parsed")),
            image=image,
            tags=[tag.get("term") for tag in entry.get("tags", []) if tag.get("term")],
        ))
    feed = parsed.feed
    return Feed(title=feed.get("title") or "", site_url=feed.get("link"),
                description=plain_text(feed.get("subtitle")) or None,
                format=parsed.get("version") or "unknown", items=items)


class _FeedLinks(HTMLParser):
    TYPES = ("application/rss+xml", "application/atom+xml", "application/feed+json", "application/json")

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and "alternate" in (attributes.get("rel") or "").lower().split() \
                and (attributes.get("type") or "").lower() in self.TYPES and attributes.get("href"):
            self.links.append(attributes["href"])


def discover_feed_url(page_html: str, base_url: str) -> Optional[str]:
    """The first <link rel="alternate" type="application/rss+xml|atom+xml|feed+json"> on a page."""
    finder = _FeedLinks()
    finder.feed(page_html[:500_000])
    return urljoin(base_url, finder.links[0]) if finder.links else None


def parse(text: str) -> Optional[Feed]:
    return parse_json_feed(text) if is_json_feed(text) else parse_xml_feed(text)
