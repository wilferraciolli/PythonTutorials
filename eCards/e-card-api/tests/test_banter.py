"""Banter: cheeky, rude-but-loving cards, for Christmas and New Year."""
from card_templates.enums import FrontArt
from conftest import guest_headers

CHRISTMAS = ["bah-humbug", "festive-menace", "naughty-list", "socks-again"]
NEW_YEAR = ["same-you", "party-animal"]


def banter(client, **params) -> list[dict]:
    return client.get("/api/templates", params={"category": "BANTER", **params}).json()["_data"]["templates"]


def test_banter_is_its_own_category_for_both_occasions(client):
    assert [t["slug"] for t in banter(client, occasion="CHRISTMAS")] == CHRISTMAS
    assert [t["slug"] for t in banter(client, occasion="NEW_YEAR")] == NEW_YEAR
    assert {t["category"] for t in banter(client)} == {"BANTER"}


def test_every_banter_design_has_its_own_artwork(client):
    arts = [t["config"]["frontArt"] for t in banter(client)]
    assert len(set(arts)) == 6
    assert all(FrontArt(art) for art in arts)


def test_banter_speaks_portuguese_and_greek(client):
    english = {t["slug"]: t for t in banter(client)}
    for language in ("pt-BR", "el-GR"):
        for t in banter(client, language=language):
            assert t["name"] != english[t["slug"]]["name"]
            assert t["config"]["defaultFrontText"] != english[t["slug"]]["config"]["defaultFrontText"]
            assert t["config"]["defaultMessage"] != english[t["slug"]]["config"]["defaultMessage"]


def test_a_banter_card_starts_with_its_cheeky_words(client):
    menace = next(t for t in banter(client) if t["slug"] == "festive-menace")
    card = client.post("/api/cards", json={"templateId": menace["id"]}, headers=guest_headers()).json()["_data"]["card"]
    assert card["frontText"] == "Merry Christmas, you festive menace."
    assert "coal" in card["insideMessage"]

    greek = client.post(
        "/api/cards", json={"templateId": menace["id"], "language": "el-GR"}, headers=guest_headers()
    ).json()["_data"]["card"]
    assert greek["frontText"] == "Καλά Χριστούγεννα, τερατάκι!"
