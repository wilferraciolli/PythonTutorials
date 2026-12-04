"""Happy New Year cards: their own designs, music, and email wording."""
from conftest import guest_headers


def new_year_templates(client) -> list[dict]:
    return client.get("/api/templates", params={"occasion": "NEW_YEAR"}).json()["_data"]["templates"]


def test_new_year_designs_are_listed_separately(client):
    templates = new_year_templates(client)
    assert [t["slug"] for t in templates] == [
        "midnight-fireworks", "champagne-toast", "stroke-of-midnight", "party-balloons", "same-you", "party-animal",
    ]
    assert {t["occasion"] for t in templates} == {"NEW_YEAR"}
    assert {t["config"]["frontArt"] for t in templates} == {
        "fireworks", "champagne", "clock", "balloons", "resolutions", "sleepy_moon",
    }
    christmas = client.get("/api/templates", params={"occasion": "CHRISTMAS"}).json()["_data"]["templates"]
    assert len(christmas) == 12


def test_a_new_year_card_with_auld_lang_syne_is_emailed_as_a_new_year_card(client, emails):
    guest = guest_headers()
    template = new_year_templates(client)[0]
    card = client.post("/api/cards", json={"templateId": template["id"]}, headers=guest).json()["_data"]["card"]
    assert card["frontText"] == "Happy New Year!"
    assert card["frontArt"] == "fireworks"

    updated = client.put(f"/api/cards/{card['id']}", json={"music": "auld_lang_syne", "frontArt": "champagne"},
                         headers=guest).json()["_data"]["card"]
    assert (updated["music"], updated["frontArt"]) == ("auld_lang_syne", "champagne")

    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "EUR", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=guest)
    card_email = next(m for m in emails.sent if m.to == ("ana@example.com",))
    assert card_email.subject == "Sam sent you a New Year card 🎆"
    assert "animated 3D New Year card" in card_email.text
    assert "Christmas" not in card_email.html
