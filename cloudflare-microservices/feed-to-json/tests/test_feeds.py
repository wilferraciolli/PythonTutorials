import json

import pytest

from feeds.parsing import plain_text

RSS = """<?xml version="1.0"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
  <title>Example Blog</title><link>https://blog.example.com/</link><description>Notes &amp; news</description>
  <item><title>Older post</title><link>https://blog.example.com/older</link><guid>older</guid>
    <pubDate>Mon, 30 Nov 2026 08:00:00 GMT</pubDate><description>&lt;p&gt;An &lt;b&gt;older&lt;/b&gt; post about Python.&lt;/p&gt;</description>
    <category>python</category></item>
  <item><title>Newer post</title><link>https://blog.example.com/newer</link><guid>newer</guid>
    <pubDate>Tue, 01 Dec 2026 09:30:00 GMT</pubDate><description>Cloudflare Workers tips.</description>
    <media:thumbnail url="https://blog.example.com/newer.png"/></item>
</channel></rss>"""

ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Atom Site</title><link href="https://atom.example.org/"/>
  <entry><title>Atom entry</title><link href="https://atom.example.org/a"/><id>urn:a</id>
    <updated>2026-12-01T10:00:00Z</updated><summary>Hello from Atom</summary><author><name>Ada</name></author></entry>
</feed>"""

JSON_FEED = json.dumps({
    "version": "https://jsonfeed.org/version/1.1", "title": "JSON Site", "home_page_url": "https://json.example.net/",
    "items": [{"id": "j1", "url": "https://json.example.net/1", "title": "JSON item",
               "content_html": "<p>Hi <i>there</i></p>", "date_published": "2026-12-01T11:00:00Z",
               "authors": [{"name": "Grace"}], "tags": ["python"]}],
})

HOME = '<html><head><link rel="alternate" type="application/rss+xml" href="/feed.xml"></head><body>Hi</body></html>'


def read(client, key, expected=200, **params):
    response = client.get("/api/feeds", params=params, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.get("/api/feeds", params={"url": "https://blog.example.com/feed.xml"}).status_code == 401


def test_rss_is_normalised_newest_first(client, key, web):
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    feed = read(client, key, url="https://blog.example.com/feed.xml")["_data"]["feed"]
    assert feed["title"] == "Example Blog" and feed["format"] == "rss20" and feed["description"] == "Notes & news"
    newer, older = feed["items"]
    assert newer["title"] == "Newer post" and newer["published"] == "2026-12-01T09:30:00Z"
    assert newer["image"] == "https://blog.example.com/newer.png"
    assert older["summary"] == "An older post about Python." and older["tags"] == ["python"]


def test_atom_and_json_feed(client, key, web):
    web.pages["https://atom.example.org/feed"] = (200, "application/atom+xml", ATOM)
    web.pages["https://json.example.net/feed.json"] = (200, "application/feed+json", JSON_FEED)
    atom = read(client, key, url="https://atom.example.org/feed")["_data"]["feed"]
    assert atom["format"] == "atom10" and atom["items"][0]["author"] == "Ada"
    data = read(client, key, url="https://json.example.net/feed.json")["_data"]["feed"]
    assert data["format"] == "json"
    assert data["items"][0] | {} == {
        "id": "j1", "title": "JSON item", "url": "https://json.example.net/1", "summary": "Hi there",
        "author": "Grace", "published": "2026-12-01T11:00:00Z", "image": None, "tags": ["python"], "feed_title": None,
    }


def test_site_url_discovers_its_feed(client, key, web):
    web.pages["https://blog.example.com/"] = (200, "text/html", HOME)
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    feed = read(client, key, url="https://blog.example.com/")["_data"]["feed"]
    assert feed["url"] == "https://blog.example.com/" and feed["feed_url"] == "https://blog.example.com/feed.xml"


def test_page_without_a_feed_is_422(client, key, web):
    web.pages["https://plain.example.com/"] = (200, "text/html", "<html><body>no feed</body></html>")
    assert "No feed found" in read(client, key, expected=422, url="https://plain.example.com/")["detail"]


def test_keyword_and_limit(client, key, web):
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    items = read(client, key, url="https://blog.example.com/feed.xml", q="PYTHON")["_data"]["feed"]["items"]
    assert [i["title"] for i in items] == ["Older post"]
    assert len(read(client, key, url="https://blog.example.com/feed.xml", limit=1)["_data"]["feed"]["items"]) == 1


def test_cache(client, key, web):
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    read(client, key, url="https://blog.example.com/feed.xml")
    second = read(client, key, url="https://blog.example.com/feed.xml")
    assert len(web.requests) == 1
    assert second["_data"]["feed"]["cached"] is True and second["_messages"][0]["value"] == "Served from cache."


@pytest.mark.parametrize("url", [
    "ftp://example.com/feed", "http://localhost/feed", "http://127.0.0.1/feed", "http://192.168.1.10/feed",
    "http://[::1]/feed", "http://nas.local/feed", "not a url",
])
def test_private_and_odd_addresses_are_refused(client, key, web, url):
    read(client, key, expected=422, url=url)
    assert web.requests == []


def test_redirect_to_a_private_address_is_refused(client, key, web):
    web.pages["https://evil.example.com/feed"] = (302, "", "http://169.254.169.254/latest/meta-data")
    read(client, key, expected=422, url="https://evil.example.com/feed")
    assert web.requests == ["https://evil.example.com/feed"]  # the private address was never requested


def test_public_redirects_are_followed(client, key, web):
    web.pages["http://blog.example.com/rss"] = (301, "", "https://blog.example.com/feed.xml")
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    feed = read(client, key, url="http://blog.example.com/rss")["_data"]["feed"]
    assert feed["feed_url"] == "https://blog.example.com/feed.xml"


def test_redirect_loop_is_502(client, key, web):
    web.pages["https://loop.example.com/a"] = (302, "", "https://loop.example.com/a")
    read(client, key, expected=502, url="https://loop.example.com/a")


def test_upstream_error_is_502(client, key, web):
    web.pages["https://down.example.com/feed"] = (500, "text/plain", "oops")
    read(client, key, expected=502, url="https://down.example.com/feed")


def test_merge(client, key, web):
    web.pages["https://blog.example.com/feed.xml"] = (200, "application/rss+xml", RSS)
    web.pages["https://json.example.net/feed.json"] = (200, "application/feed+json", JSON_FEED)
    body = client.post("/api/feeds/merge", headers=key, json={"urls": [
        "https://blog.example.com/feed.xml", "https://json.example.net/feed.json", "https://down.example.com/x",
    ]}).json()
    merged = body["_data"]["merged"]
    assert [i["title"] for i in merged["items"]] == ["JSON item", "Newer post", "Older post"]
    assert merged["items"][0]["feed_title"] == "JSON Site"
    assert merged["sources"][2]["error"].startswith("The site answered 404")
    assert body["_messages"][0]["type"] == "WARNING"


def test_merge_all_failing_is_502(client, key):
    response = client.post("/api/feeds/merge", headers=key, json={"urls": ["https://down.example.com/x"]})
    assert response.status_code == 502


def test_plain_text_cuts_at_a_word():
    assert plain_text("<p>" + "word " * 200 + "</p>", 20) == "word word word word…"
