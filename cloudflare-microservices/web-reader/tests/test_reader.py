import pytest

ARTICLE = """<!doctype html><html lang="en"><head>
<title>Fallback title</title>
<meta name="description" content="How to deploy Python to Cloudflare.">
<meta property="og:title" content="Deploying Python Workers">
<meta property="og:image" content="/cover.png">
<meta property="og:site_name" content="Example Blog">
<meta property="article:published_time" content="2026-11-30T09:00:00Z">
<link rel="canonical" href="https://blog.example.com/python-workers">
<link rel="icon" href="/favicon.svg">
</head><body>
<nav><a href="/">Home</a> <a href="/about">About</a></nav>
<header>Example Blog header</header>
<main>
  <h1>Deploying Python Workers</h1>
  <p>Python Workers run on <a href="https://pyodide.org">Pyodide</a>. See <a href="/guides/start#setup">the guide</a>.</p>
  <p><img src="/diagram.png" alt="diagram"> The product costs NZD 19.99 per month after the free tier ends, which is plenty.</p>
  <script>trackEverything()</script>
</main>
<aside>Related posts</aside>
<footer>© Example</footer>
</body></html>"""

URL = "https://blog.example.com/python-workers"


def read(client, key, expected=200, **body):
    body.setdefault("url", URL)
    response = client.post("/api/reads", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.post("/api/reads", json={"url": URL}).status_code == 401


def test_markdown_keeps_only_the_main_content(client, key, web):
    web.pages[URL] = (200, "text/html; charset=utf-8", ARTICLE)
    page = read(client, key)["_data"]["page"]
    markdown = page["markdown"]
    assert markdown.startswith("# Deploying Python Workers")
    assert "[Pyodide](https://pyodide.org)" in markdown
    assert "[the guide](https://blog.example.com/guides/start#setup)" in markdown
    assert "![diagram](https://blog.example.com/diagram.png)" in markdown
    for noise in ("Home", "Example Blog header", "Related posts", "©", "trackEverything"):
        assert noise not in markdown
    assert page["title"] == "Deploying Python Workers" and page["rendered"] is False


def test_metadata(client, key, web):
    web.pages[URL] = (200, "text/html", ARTICLE)
    meta = read(client, key, format="METADATA")["_data"]["page"]["metadata"]
    assert meta["title"] == "Deploying Python Workers"
    assert meta["description"] == "How to deploy Python to Cloudflare."
    assert meta["canonical_url"] == URL and meta["language"] == "en" and meta["site_name"] == "Example Blog"
    assert meta["image"] == "https://blog.example.com/cover.png"
    assert meta["favicon"] == "https://blog.example.com/favicon.svg"
    assert meta["published"] == "2026-11-30T09:00:00Z"
    assert meta["open_graph"]["og:title"] == "Deploying Python Workers"


def test_links(client, key, web):
    web.pages[URL] = (200, "text/html", ARTICLE)
    links = read(client, key, format="LINKS")["_data"]["page"]["links"]
    by_url = {link["url"]: link for link in links}
    assert by_url["https://pyodide.org"]["internal"] is False
    assert by_url["https://blog.example.com/guides/start"]["text"] == "the guide"   # fragment dropped
    assert by_url["https://blog.example.com/about"]["internal"] is True             # nav links listed too


def test_json_extraction(client, key, web, llm):
    web.pages[URL] = (200, "text/html", ARTICLE)
    page = read(client, key, format="JSON", fields={"price": "monthly price as a number", "currency": "ISO code",
                                                     "author": "who wrote it"})["_data"]["page"]
    assert page["data"] == {"price": 19.99, "currency": "NZD", "author": None}   # invented key dropped, missing null
    assert page["provider"] == "groq"
    prompt = llm.requests[0]["messages"]
    assert '"price": monthly price as a number' in prompt[0]["content"]
    assert prompt[1]["content"].startswith("<page>\n# Deploying Python Workers")


@pytest.mark.parametrize("body", [
    {"format": "JSON"},                                   # no fields
    {"format": "JSON", "fields": {"Bad Name": "x"}},
    {"format": "MARKDOWN", "fields": {"a": "b"}},         # fields only with JSON
])
def test_field_rules(client, key, web, body):
    web.pages[URL] = (200, "text/html", ARTICLE)
    read(client, key, expected=422, **body)


def test_render_js(client, key, browser, web):
    page = read(client, key, render_js=True)["_data"]["page"]
    assert page["rendered"] is True and page["markdown"].startswith("Loaded by JavaScript.")
    assert browser.requests[0]["url"] == URL and web.requests == []
    again = read(client, key, render_js=True)
    assert len(browser.requests) == 1 and again["_data"]["page"]["cached"] is True


def test_render_js_not_configured_is_503(client, key, service_options):
    service_options["renderer"] = False
    read(client, key, expected=503, render_js=True)


def test_thin_page_suggests_render_js(client, key, web):
    web.pages[URL] = (200, "text/html", "<html><body><div id=app></div><script>render()</script></body></html>")
    body = read(client, key)
    assert "render_js" in body["_messages"][0]["value"]


def test_plain_text_page(client, key, web):
    web.pages["https://example.com/robots.txt"] = (200, "text/plain", "User-agent: *\nDisallow:\n")
    page = read(client, key, url="https://example.com/robots.txt")["_data"]["page"]
    assert page["markdown"] == "User-agent: *\nDisallow:"


def test_cache(client, key, web):
    web.pages[URL] = (200, "text/html", ARTICLE)
    read(client, key)
    assert read(client, key)["_data"]["page"]["cached"] is True and len(web.requests) == 1


@pytest.mark.parametrize("url", ["http://localhost/", "http://10.1.2.3/", "file:///etc/passwd"])
def test_private_addresses_are_refused(client, key, web, url):
    read(client, key, expected=422, url=url)
    assert web.requests == []


def test_redirect_to_private_is_refused_before_requesting(client, key, web):
    web.pages["https://short.example/x"] = (302, "", "http://127.0.0.1:8080/admin")
    read(client, key, expected=422, url="https://short.example/x")
    assert web.requests == ["https://short.example/x"]
