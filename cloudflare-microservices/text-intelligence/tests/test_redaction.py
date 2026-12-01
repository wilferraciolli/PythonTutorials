import pytest

from conftest import post
from text.enums import PiiType
from text.pii import Span, find_regex_pii, mask, resolve_overlaps

LETTER = (
    "Hi, I'm Jane Doe (jane.doe@example.com, +64 21 555 0199). Card 4111 1111 1111 1111, "
    "IBAN GB82 WEST 1234 5698 7654 32, server 192.168.1.20. I live at 12 Queen Street, Auckland."
)


def types_found(text: str) -> list[tuple[str, str]]:
    return [(span.type.value, text[span.start:span.end]) for span in resolve_overlaps(find_regex_pii(text))]


def test_regex_finds_fixed_shape_data():
    assert types_found(LETTER) == [
        ("EMAIL", "jane.doe@example.com"),
        ("PHONE", "+64 21 555 0199"),
        ("CREDIT_CARD", "4111 1111 1111 1111"),
        ("IBAN", "GB82 WEST 1234 5698 7654 32"),
        ("IP_ADDRESS", "192.168.1.20"),
    ]


@pytest.mark.parametrize("text", [
    "Order 4111 1111 1111 1112 shipped",     # fails the Luhn check
    "Version 1.2.3.4567 released",           # not an IP address
    "GB00 WEST 1234 5698 7654 32",           # bad IBAN checksum
    "In 2026 we sold 1500 units",            # numbers, not a phone
    "Released 999.999.999.999",              # octets out of range
])
def test_regex_ignores_lookalikes(text):
    assert types_found(text) == []


def test_overlaps_keep_the_longer_match():
    spans = [Span(PiiType.PHONE, 5, 15), Span(PiiType.CREDIT_CARD, 0, 19), Span(PiiType.EMAIL, 20, 30)]
    assert resolve_overlaps(spans) == [Span(PiiType.CREDIT_CARD, 0, 19), Span(PiiType.EMAIL, 20, 30)]


def test_mask():
    assert mask("call 555 0199 now", [Span(PiiType.PHONE, 5, 13)]) == "call [PHONE] now"


# --- Endpoint -----------------------------------------------------------------

def test_regex_only_needs_no_ai_provider(client, key):
    body = post(client, key, "/redactions", {"text": LETTER, "use_llm": False})
    result = body["_data"]["redaction"]
    assert result["provider"] == "regex" and result["model"] is None
    assert "[EMAIL]" in result["redacted_text"] and "jane.doe" not in result["redacted_text"]
    assert "Jane Doe" in result["redacted_text"]  # names need the LLM
    email = next(e for e in result["entities"] if e["type"] == "EMAIL")
    assert LETTER[email["start"]:email["end"]] == "jane.doe@example.com"


def test_llm_adds_names_and_addresses(client, key, use_providers, groq):
    use_providers(groq.candidate("groq", "m"))
    groq.answer({"entities": [
        {"type": "PERSON", "text": "Jane Doe"},
        {"type": "ADDRESS", "text": "12 Queen Street, Auckland"},
        {"type": "PERSON", "text": "John Smith"},           # not in the text: ignored
        {"type": "EMAIL", "text": "jane.doe@example.com"},   # regex's job: ignored
    ]})
    result = post(client, key, "/redactions", {"text": LETTER})["_data"]["redaction"]
    assert result["redacted_text"] == (
        "Hi, I'm [PERSON] ([EMAIL], [PHONE]). Card [CREDIT_CARD], IBAN [IBAN], server [IP_ADDRESS]. "
        "I live at [ADDRESS]."
    )
    assert result["provider"] == "groq"


def test_types_filter(client, key):
    result = post(client, key, "/redactions",
                  {"text": LETTER, "use_llm": False, "types": ["EMAIL"]})["_data"]["redaction"]
    assert [e["type"] for e in result["entities"]] == ["EMAIL"]
    assert "+64 21 555 0199" in result["redacted_text"]


def test_redactions_are_never_cached(client, key):
    post(client, key, "/redactions", {"text": LETTER, "use_llm": False})
    second = post(client, key, "/redactions", {"text": LETTER, "use_llm": False})
    assert second["_messages"] == []
