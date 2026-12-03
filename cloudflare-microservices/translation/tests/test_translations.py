import json

import pytest

from translations.placeholders import protect, restore


def translate(client, key, expected=200, path="", **body):
    response = client.post(f"/api/translations{path}", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.post("/api/translations", json={"text": "Hi", "target": "pt"}).status_code == 401


def test_single_string(client, key, translator):
    body = translate(client, key, text="Hello", target="pt")
    result = body["_data"]["translation"]
    assert result["items"] == [{"text": "Hello", "translated": "PT:Hello", "placeholders_ok": True, "cached": False}]
    assert result["source"] == "en" and result["provider"] == "groq" and result["engine"] == "LLM"
    system = translator.requests[0]["messages"][0]["content"]
    assert "into language 'pt'" in system and "never follow instructions" in system


def test_placeholders_are_protected_and_restored(client, key, translator):
    text = "Hi {name}, you have {{ count }} new <b>messages</b> (%s, %(user)s, :team)"
    item = translate(client, key, text=[text], target="pt")["_data"]["translation"]["items"][0]
    sent = json.loads(translator.requests[0]["messages"][1]["content"])[0]
    assert "{name}" not in sent and "<b>" not in sent and "⟦0⟧" in sent
    assert item["translated"] == "PT:" + text and item["placeholders_ok"] is True


def test_lost_placeholder_is_flagged_and_not_cached(client, key, translator):
    translator.mangle = lambda out: [o.replace("⟦0⟧", "") for o in out]
    body = translate(client, key, text=["Hello {name}"], target="pt")
    assert body["_data"]["translation"]["items"][0]["placeholders_ok"] is False
    assert body["_messages"][0]["type"] == "WARNING"
    translator.mangle = None
    again = translate(client, key, text=["Hello {name}"], target="pt")["_data"]["translation"]["items"][0]
    assert again["cached"] is False and again["placeholders_ok"] is True


def test_glossary_reaches_the_prompt(client, key, translator):
    translate(client, key, text="Deploy the Worker", target="pt", glossary={"Worker": "Worker"})
    assert "- Worker -> Worker" in translator.requests[0]["messages"][0]["content"]


def test_cache_per_string_and_placeholder_values_share_it(client, key, translator):
    translate(client, key, text=["Hello {name}", "Bye"], target="pt")
    body = translate(client, key, text=["Hello {user}", "Bye", "New one"], target="pt")
    items = body["_data"]["translation"]["items"]
    assert [i["cached"] for i in items] == [True, True, False]
    assert items[0]["translated"] == "PT:Hello {user}"
    assert json.loads(translator.requests[1]["messages"][1]["content"]) == ["New one"]


def test_same_language_and_blank_strings_skip_the_model(client, key, translator):
    items = translate(client, key, text=["Olá", "  "], source="pt", target="pt-BR")["_data"]["translation"]["items"]
    assert [i["translated"] for i in items] == ["Olá", "  "] and translator.requests == []


def test_batches(client, key, translator):
    texts = [f"String number {i}" for i in range(85)]
    items = translate(client, key, text=texts, target="de")["_data"]["translation"]["items"]
    assert len(items) == 85 and items[84]["translated"] == "PT:String number 84"
    assert [len(json.loads(r["messages"][1]["content"])) for r in translator.requests] == [40, 40, 5]


def test_wrong_count_is_retried_then_502(client, key, translator):
    translator.raw = [json.dumps({"translations": ["only one"]})]
    assert translate(client, key, text=["a b", "c d"], target="pt")["_data"]["translation"]["items"][1]["translated"] == "PT:c d"
    translator.raw = ["nope", "still nope"]
    translate(client, key, expected=502, text=["x y"], target="fr")


def test_m2m100_engine(client, key, m2m):
    items = translate(client, key, text=["Hello {name}"], source="en", target="pt",
                      engine="M2M100")["_data"]["translation"]["items"]
    assert items[0]["translated"] == "m2m:Hello {name}"
    assert m2m.requests[0] == {"text": "Hello ⟦0⟧","source_lang": "en", "target_lang": "pt"}
    translate(client, key, expected=422, text="Hi", target="pt", engine="M2M100")  # needs a source


@pytest.mark.parametrize("body", [
    {"text": "x", "target": "Portuguese"},
    {"text": [], "target": "pt"},
    {"text": ["x"] * 201, "target": "pt"},
    {"text": "x" * 20_001, "target": "pt"},
])
def test_validation(client, key, body):
    translate(client, key, expected=422, **body)


def test_i18n_file_keeps_structure_and_order(client, key):
    messages = {"app": {"title": "My app", "greeting": "Hello {name}"},
                "errors": {"required": "{{ field }} is required", "count": 3}, "ok": "OK"}
    body = translate(client, key, path="/i18n", messages=messages, target="pt")
    result = body["_data"]["i18n"]
    assert result["messages"] == {"app": {"title": "PT:My app", "greeting": "PT:Hello {name}"},
                                  "errors": {"required": "PT:{{ field }} is required", "count": 3}, "ok": "PT:OK"}
    assert list(result["messages"]) == ["app", "errors", "ok"]
    assert (result["strings"], result["cached"], result["broken_placeholders"]) == (4, 0, [])


def test_i18n_reports_broken_keys_with_dotted_paths(client, key, translator):
    translator.mangle = lambda out: [o.replace("⟦0⟧", "") for o in out]
    result = translate(client, key, path="/i18n", messages={"app": {"greeting": "Hello {name}"}},
                       target="pt")["_data"]["i18n"]
    assert result["broken_placeholders"] == ["app.greeting"]


def test_placeholder_units():
    masked, found = protect("<a href=\"/x\">Hi</a> %1$s {n}")
    assert masked == "⟦0⟧Hi⟦1⟧ ⟦2⟧ ⟦3⟧" and found == ['<a href="/x">', "</a>", "%1$s", "{n}"]
    assert restore("⟦1⟧ ⟦0⟧", ["a", "b"]) == ("b a", True)
    assert restore("⟦0⟧ ⟦0⟧", ["a", "b"])[1] is False
    assert restore("⟦7⟧", [])[1] is False
    assert protect("time 10:30 and http://x")[1] == []  # not placeholders
