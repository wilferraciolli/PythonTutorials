"""Languages: designs in Portuguese (Brazil) and Greek, cards that remember their language, and emails in it."""
from datetime import datetime

from conftest import guest_headers

from core.language import Language
from core.money import Currency
from deliveries.email_text import TEXT, format_date, format_money


def tree(client, language: str | None = None) -> dict:
    params = {"occasion": "CHRISTMAS", **({"language": language} if language else {})}
    templates = client.get("/api/templates", params=params).json()["_data"]["templates"]
    return next(t for t in templates if t["slug"] == "o-christmas-tree")


def test_designs_are_listed_in_each_language(client):
    assert tree(client)["config"]["defaultFrontText"] == "Merry Christmas"
    assert tree(client, "en-GB")["config"]["defaultFrontText"] == "Merry Christmas"

    brazil = tree(client, "pt-BR")
    assert brazil["name"] == "Árvore de Natal"
    assert brazil["config"]["defaultFrontText"] == "Feliz Natal"

    greek = tree(client, "el-GR")
    assert greek["name"] == "Χριστουγεννιάτικο Δέντρο"
    assert greek["config"]["defaultFrontText"] == "Καλά Χριστούγεννα"
    # The artwork and colours are the same design.
    assert greek["config"]["frontArt"] == brazil["config"]["frontArt"] == tree(client)["config"]["frontArt"]

    one = client.get(f"/api/templates/{brazil['id']}", params={"language": "pt-BR"}).json()["_data"]["template"]
    assert one["name"] == "Árvore de Natal"


def test_every_design_is_translated(client):
    for language in ("pt-BR", "el-GR"):
        english = client.get("/api/templates").json()["_data"]["templates"]
        translated = client.get("/api/templates", params={"language": language}).json()["_data"]["templates"]
        for en, other in zip(english, translated):
            assert other["name"] != en["name"], (language, en["slug"])
            assert other["config"]["defaultMessage"] != en["config"]["defaultMessage"], (language, en["slug"])


def test_an_unknown_language_is_refused(client):
    assert client.get("/api/templates", params={"language": "xx-XX"}).status_code in (400, 422)


def test_a_greek_card_starts_in_greek_and_is_emailed_in_greek(client, emails):
    guest = guest_headers()
    card = client.post("/api/cards", json={"templateId": tree(client)["id"], "language": "el-GR"},
                       headers=guest).json()["_data"]["card"]
    assert card["language"] == "el-GR"
    assert card["frontText"] == "Καλά Χριστούγεννα"
    assert card["title"] == "Χριστουγεννιάτικο Δέντρο"
    assert card["template"]["name"] == "Χριστουγεννιάτικο Δέντρο"

    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "EUR", "senderName": "Νίκος", "senderEmail": "nikos@example.com",
        "recipients": [{"name": "Μαρία", "email": "maria@example.com"}],
    }, headers=guest)

    card_email = next(m for m in emails.sent if m.to == ("maria@example.com",))
    assert card_email.subject == "Έλαβες μια χριστουγεννιάτικη κάρτα από Νίκος 🎄"
    assert "Άνοιξε την κάρτα σου" in card_email.html
    assert 'lang="el-GR"' in card_email.html
    receipt = next(m for m in emails.sent if m.to == ("nikos@example.com",))
    assert receipt.subject.startswith("Η παραγγελία σου στο eCards")
    assert "Ευχαριστούμε, Νίκος!" in receipt.text
    assert "Σύνολο: 2,99 €" in receipt.text


def test_a_card_can_switch_language_and_keeps_what_was_written(client, emails):
    guest = guest_headers()
    card = client.post("/api/cards", json={"templateId": tree(client)["id"]}, headers=guest).json()["_data"]["card"]
    assert card["language"] == "en-GB"

    updated = client.put(f"/api/cards/{card['id']}", json={"language": "pt-BR"}, headers=guest).json()["_data"]["card"]
    assert updated["language"] == "pt-BR"
    assert updated["frontText"] == "Merry Christmas"  # the sender's text is never rewritten

    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Ana", "senderEmail": "ana@example.com",
        "recipients": [{"name": "João", "email": "joao@example.com"}],
    }, headers=guest)
    card_email = next(m for m in emails.sent if m.to == ("joao@example.com",))
    assert card_email.subject == "Ana enviou um cartão de Natal para você 🎄"
    assert "Abrir o seu cartão" in card_email.html


def test_every_language_has_every_email_sentence():
    for language in Language:
        assert set(TEXT[language]) == set(TEXT[Language.EN_GB]), language


def test_money_is_written_the_local_way():
    assert format_money(Language.EN_GB, 249, Currency.GBP) == "£2.49"
    assert format_money(Language.PT_BR, 229, Currency.EUR) == "€ 2,29"
    assert format_money(Language.EL_GR, 229, Currency.EUR) == "2,29 €"


def test_dates_are_written_the_local_way():
    christmas = datetime(2026, 12, 25, 7, 0)
    assert format_date(Language.EN_GB, christmas) == "25 December 2026"
    assert format_date(Language.PT_BR, christmas) == "25 de dezembro de 2026"
    assert format_date(Language.EL_GR, christmas) == "25 Δεκεμβρίου 2026"
