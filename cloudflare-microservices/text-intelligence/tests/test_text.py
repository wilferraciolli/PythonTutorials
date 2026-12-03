import pytest

from conftest import post

TEXT = "The new release is fast and the docs are great, but setup on Windows was painful."


@pytest.fixture
def groq_only(use_providers, groq):
    use_providers(groq.candidate("groq", "llama-3.1-8b-instant"))
    return groq


# --- Auth and configuration ---------------------------------------------------

def test_needs_an_api_key(client, groq_only):
    assert client.post("/api/sentiments", json={"text": TEXT}).status_code == 401


def test_needs_the_right_scope(client, groq_only, wrong_scope_key):
    assert client.post("/api/sentiments", json={"text": TEXT}, headers=wrong_scope_key).status_code == 403


def test_no_provider_configured_is_503(client, key):
    response = client.post("/api/sentiments", json={"text": TEXT}, headers=key)
    assert response.status_code == 503
    assert "No AI provider" in response.json()["detail"]


def test_provider_settings_select_groq(client, key, monkeypatch):
    # The real get_text_service: with Groq configured it is the only candidate.
    from wiltech_labs_ai import get_fallback_ai
    from starlette.requests import Request

    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    monkeypatch.setenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_MODEL", "llama-3.1-8b-instant")
    ai = get_fallback_ai(Request({"type": "http", "headers": []}), ("groq", "cloudflare"))
    assert ai.providers == ("groq",)


def test_text_length_is_limited(client, key, groq_only):
    post(client, key, "/sentiments", {"text": "x" * 12_001}, expected=422)


# --- Operations ---------------------------------------------------------------

def test_sentiment(client, key, groq_only):
    groq_only.answer({"label": "mixed", "score": 0.2})
    body = post(client, key, "/sentiments", {"text": TEXT})
    result = body["_data"]["sentiment"]
    assert result["label"] == "MIXED"
    assert result["score"] == 0.2
    assert result["provider"] == "groq"
    assert result["model"] == "llama-3.1-8b-instant"
    assert body["_metadata"] == {} and body["_messages"] == []

    sent = groq_only.requests[0]
    assert sent["temperature"] == 0
    assert sent["response_format"] == {"type": "json_object"}
    assert groq_only.last_user_message == f"<text>\n{TEXT}\n</text>"


def test_summary_paragraph_and_bullets(client, key, groq_only):
    groq_only.answer({"summary": "Fast release with good docs; Windows setup is hard."})
    paragraph = post(client, key, "/summaries", {"text": TEXT})["_data"]["summary"]
    assert paragraph["summary"].startswith("Fast release")
    assert paragraph["bullets"] is None

    groq_only.answer({"bullets": ["Fast", "Good docs", " ", "Windows setup is painful"]})
    bullets = post(client, key, "/summaries", {"text": TEXT, "style": "BULLETS"})["_data"]["summary"]
    assert bullets["bullets"] == ["Fast", "Good docs", "Windows setup is painful"]
    assert bullets["summary"] == "- Fast\n- Good docs\n- Windows setup is painful"


def test_classification_keeps_only_offered_labels(client, key, groq_only):
    groq_only.answer({"labels": [
        {"label": "bug report", "confidence": 0.4},
        {"label": "Feedback", "confidence": 0.9},
        {"label": "spam", "confidence": 0.99},           # not offered: dropped
    ]})
    body = {"text": TEXT, "labels": ["Feedback", "Bug report", "Question"], "multi_label": True}
    result = post(client, key, "/classifications", body)["_data"]["classification"]
    assert result["labels"] == [{"label": "Feedback", "confidence": 0.9}, {"label": "Bug report", "confidence": 0.4}]


def test_single_label_returns_the_best_one(client, key, groq_only):
    groq_only.answer({"labels": [{"label": "Question", "confidence": 0.3}, {"label": "Feedback", "confidence": 0.8}]})
    result = post(client, key, "/classifications",
                  {"text": TEXT, "labels": ["Feedback", "Question"]})["_data"]["classification"]
    assert result["labels"] == [{"label": "Feedback", "confidence": 0.8}]


@pytest.mark.parametrize("labels", [["only-one"], ["A", "a"], []])
def test_classification_label_rules(client, key, groq_only, labels):
    post(client, key, "/classifications", {"text": TEXT, "labels": labels}, expected=422)


def test_entities_drop_invented_ones(client, key, groq_only):
    text = "Ada Lovelace met Charles Babbage in London in 1833."
    groq_only.answer({"entities": [
        {"type": "person", "text": "Ada Lovelace"},
        {"type": "PERSON", "text": "Charles Babbage"},
        {"type": "LOCATION", "text": "London"},
        {"type": "DATE", "text": "1833"},
        {"type": "PERSON", "text": "Alan Turing"},       # not in the text
        {"type": "PLANET", "text": "London"},            # unknown type -> OTHER
    ]})
    result = post(client, key, "/entities", {"text": text})["_data"]["entityExtraction"]
    assert [(e["type"], e["text"]) for e in result["entities"]] == [
        ("PERSON", "Ada Lovelace"), ("PERSON", "Charles Babbage"), ("LOCATION", "London"), ("DATE", "1833"),
        ("OTHER", "London"),
    ]


def test_keywords_are_unique_and_capped(client, key, groq_only):
    groq_only.answer({"keywords": ["release", "docs", "release", "windows", "setup"]})
    result = post(client, key, "/keywords", {"text": TEXT, "max_keywords": 3})["_data"]["keywords"]
    assert result["keywords"] == ["release", "docs", "windows"]


# --- Robustness ---------------------------------------------------------------

def test_reply_wrapped_in_prose_is_accepted(client, key, groq_only):
    groq_only.answer('Sure! ```json\n{"label": "POSITIVE", "score": 0.8}\n```')
    assert post(client, key, "/sentiments", {"text": TEXT})["_data"]["sentiment"]["label"] == "POSITIVE"


def test_bad_json_is_retried_once_with_the_reason(client, key, groq_only):
    groq_only.answer({"label": "HAPPY", "score": 3}).answer({"label": "POSITIVE", "score": 0.7})
    assert post(client, key, "/sentiments", {"text": TEXT})["_data"]["sentiment"]["score"] == 0.7
    retry = groq_only.requests[1]["messages"]
    assert retry[-2]["role"] == "assistant"
    assert "could not be used" in retry[-1]["content"]


def test_two_bad_answers_are_502(client, key, groq_only):
    groq_only.answer("no json here").answer({"labels": [{"label": "nope", "confidence": 1}]})
    post(client, key, "/sentiments", {"text": TEXT}, expected=502)


def test_falls_back_to_workers_ai_when_groq_is_rate_limited(client, key, use_providers, groq, workers_ai):
    use_providers(groq.candidate("groq", "llama-3.1-8b-instant"),
                  workers_ai.candidate("cloudflare", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"))
    groq.fail(429)
    workers_ai.answer({"label": "NEUTRAL", "score": 0})
    body = post(client, key, "/sentiments", {"text": TEXT})
    assert body["_data"]["sentiment"]["provider"] == "cloudflare"
    assert body["_messages"] == [{"type": "INFO", "value": "Answered by cloudflare; groq was unavailable."}]


def test_every_provider_down_is_502(client, key, use_providers, groq, workers_ai):
    use_providers(groq.candidate("groq", "m"), workers_ai.candidate("cloudflare", "m"))
    groq.fail(503)
    workers_ai.fail(500)
    post(client, key, "/sentiments", {"text": TEXT}, expected=502)


# --- Cache --------------------------------------------------------------------

def test_same_request_is_answered_from_the_cache(client, key, groq_only):
    groq_only.answer({"keywords": ["release"]})
    first = post(client, key, "/keywords", {"text": TEXT})
    second = post(client, key, "/keywords", {"text": TEXT})
    assert len(groq_only.requests) == 1
    assert second["_data"] == first["_data"]
    assert second["_messages"] == [{"type": "INFO", "value": "Served from cache."}]

    groq_only.answer({"keywords": ["docs"]})  # a different option is a different question
    post(client, key, "/keywords", {"text": TEXT, "max_keywords": 5})
    assert len(groq_only.requests) == 2


def test_cache_can_be_turned_off(client, key, use_providers, groq):
    use_providers(groq.candidate("groq", "m"), cache_enabled=False)
    groq.answer({"keywords": ["a"]}).answer({"keywords": ["a"]})
    post(client, key, "/keywords", {"text": TEXT})
    post(client, key, "/keywords", {"text": TEXT})
    assert len(groq.requests) == 2
