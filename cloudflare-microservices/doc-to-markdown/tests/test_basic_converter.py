from conversions.converters.basic import csv_to_markdown, html_to_markdown


def test_html_to_markdown():
    html = """
    <html><head><title>t</title><style>p { color: red }</style></head><body>
      <h1>Title</h1>
      <p>Hello <b>world</b> and <a href="https://x.io">a link</a>.</p>
      <ul><li>one</li><li>two</li></ul>
      <ol><li>first</li><li>second</li></ol>
      <table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>2 | 3</td></tr></table>
      <pre>code
  indented</pre>
      <script>alert("no")</script>
    </body></html>
    """
    markdown = html_to_markdown(html)
    assert markdown.startswith("# Title")
    assert "Hello **world** and [a link](https://x.io)." in markdown
    assert "- one\n- two" in markdown
    assert "1. first\n2. second" in markdown
    assert "| A | B |\n| --- | --- |\n| 1 | 2 \\| 3 |" in markdown
    assert "```\ncode\n  indented\n```" in markdown
    assert "alert" not in markdown and "color" not in markdown


def test_csv_detects_the_delimiter():
    assert csv_to_markdown("name;qty\nWidget;2\nGadget;10\n") == (
        "| name | qty |\n| --- | --- |\n| Widget | 2 |\n| Gadget | 10 |"
    )


def test_ragged_csv_rows_are_padded():
    assert csv_to_markdown("a,b,c\n1\n") == "| a | b | c |\n| --- | --- | --- |\n| 1 |  |  |"
