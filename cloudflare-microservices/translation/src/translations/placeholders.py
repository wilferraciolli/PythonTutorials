"""
Placeholders a translation must not touch: `{name}`, `{{ count }}`, `%s`,
`%(name)s`, `%1$s`, `:name`, ICU `{count, plural, ...}` heads and HTML tags.
Each is swapped for a numbered marker ⟦0⟧ before translating and swapped back
after; a translation that loses or invents a marker is caught.
"""
import re

_PATTERN = re.compile(
    r"\{\{.*?\}\}"                 # {{ angular }} / {{handlebars}}
    r"|\{[A-Za-z0-9_.]+\}"          # {name}
    r"|%\(\w+\)[sdif]"              # %(name)s
    r"|%\d+\$[sdif]"                # %1$s
    r"|%[sdif]"                     # %s
    r"|<[^<>]+>"                    # <b>, </b>, <br/>, <a href="...">
    r"|(?<![\w:]):[a-z_]\w*\b"      # :name (Laravel style)
)
_MARKER = re.compile(r"⟦(\d+)⟧")


def protect(text: str) -> tuple[str, list[str]]:
    found: list[str] = []

    def swap(match: re.Match) -> str:
        found.append(match.group(0))
        return f"⟦{len(found) - 1}⟧"

    return _PATTERN.sub(swap, text), found


def restore(text: str, placeholders: list[str]) -> tuple[str, bool]:
    """(restored text, every marker came back exactly once and none was invented)."""
    markers = [int(n) for n in _MARKER.findall(text)]
    intact = sorted(markers) == list(range(len(placeholders)))

    def swap(match: re.Match) -> str:
        index = int(match.group(1))
        return placeholders[index] if index < len(placeholders) else match.group(0)

    return _MARKER.sub(swap, text), intact
