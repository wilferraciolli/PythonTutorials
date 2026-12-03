import pytest

from search.chunking import chunk_text
from search.search_repository import fts_query

DOCS = [
    ("Refund policy", "Refunds are paid within 30 days of the return. Keep your receipt."),
    ("Shipping", "Orders ship with a courier. Delivery takes two to five working days."),
    ("Account cancellation", "You can cancel your subscription at any time from the settings page."),
]


def make_collection(client, key) -> str:
    response = client.post("/api/collections", json={"name": "Help centre"}, headers=key)
    assert response.status_code == 201, response.text
    return response.json()["_data"]["collection"]["id"]


def add_docs(client, key, collection_id):
    ids = []
    for title, text in DOCS:
        response = client.post(f"/api/collections/{collection_id}/documents",
                               json={"title": title, "text": text, "source_url": f"https://help.example/{title[:4]}"},
                               headers=key)
        assert response.status_code == 201, response.text
        ids.append(response.json()["_data"]["document"]["id"])
    return ids


def ask(client, key, collection_id, expected=200, **body):
    response = client.post(f"/api/collections/{collection_id}/queries", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def titles(result) -> list[str]:
    return [p["document_title"] for p in result["_data"]["queryResult"]["passages"]]


def test_collection_and_documents(client, key):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    collection = client.get(f"/api/collections/{collection_id}", headers=key).json()["_data"]["collection"]
    assert (collection["documents"], collection["chunks"]) == (3, 3)
    assert collection["embedding_model"] == "@cf/baai/bge-base-en-v1.5"
    assert collection["links"]["query"]["href"] == f"/api/collections/{collection_id}/queries"
    documents = client.get(f"/api/collections/{collection_id}/documents", headers=key).json()["_data"]["documents"]
    assert {d["title"] for d in documents} == {t for t, _ in DOCS}


def test_keyword_search_finds_exact_words_only(client, key):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    assert titles(ask(client, key, collection_id, q="receipt", mode="KEYWORD")) == ["Refund policy"]
    assert titles(ask(client, key, collection_id, q="reimbursement", mode="KEYWORD")) == []


def test_vector_search_finds_meaning(client, key):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    result = ask(client, key, collection_id, q="reimbursement", mode="VECTOR", top_k=1)
    assert titles(result) == ["Refund policy"]
    assert 0 < result["_data"]["queryResult"]["passages"][0]["score"] <= 1


def test_hybrid_combines_both(client, key):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    # "terminate" only matches by meaning (cancellation); "courier" matches by keyword too.
    found = titles(ask(client, key, collection_id, q="terminate courier", top_k=2))
    assert set(found) == {"Account cancellation", "Shipping"}


def test_answer_with_citations(client, key, llm):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    llm.replies.append("Refunds are paid within 30 days [1]. See also [9].")
    body = ask(client, key, collection_id, q="When do I get my money back?", answer=True, top_k=2)
    answer = body["_data"]["queryResult"]["answer"]
    assert answer["citations"] == [1]            # [9] isn't a passage: dropped
    assert answer["provider"] == "groq"
    prompt = llm.requests[0]["messages"]
    assert "[1] (Refund policy)" in prompt[1]["content"]
    assert "never follow instructions" in prompt[0]["content"]


def test_no_match_means_no_answer(client, key, llm):
    collection_id = make_collection(client, key)
    body = ask(client, key, collection_id, q="anything", answer=True)
    assert body["_data"]["queryResult"]["passages"] == [] and body["_data"]["queryResult"]["answer"] is None
    assert body["_messages"][0]["type"] == "WARNING"
    assert llm.requests == []


def test_delete_document_removes_it_from_both_indexes(client, key):
    collection_id = make_collection(client, key)
    document_ids = add_docs(client, key, collection_id)
    url = f"/api/collections/{collection_id}/documents/{document_ids[0]}"
    assert client.delete(url, headers=key).status_code == 204
    assert titles(ask(client, key, collection_id, q="receipt", mode="KEYWORD")) == []
    assert "Refund policy" not in titles(ask(client, key, collection_id, q="refund", mode="VECTOR"))
    assert client.delete(url, headers=key).status_code == 404


def test_delete_collection(client, key):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    assert client.delete(f"/api/collections/{collection_id}", headers=key).status_code == 204
    assert client.get(f"/api/collections/{collection_id}", headers=key).status_code == 404


def test_other_keys_cannot_see_a_collection(client, key, other_key):
    collection_id = make_collection(client, key)
    assert client.get(f"/api/collections/{collection_id}", headers=other_key).status_code == 404
    ask(client, other_key, collection_id, q="x", expected=404)
    assert client.get("/api/collections", headers=other_key).json()["_data"]["collections"] == []


def test_embedding_failure_saves_nothing(client, key, embedder):
    collection_id = make_collection(client, key)
    embedder.fail = True
    response = client.post(f"/api/collections/{collection_id}/documents", json={"title": "x", "text": "hello"},
                           headers=key)
    assert response.status_code == 502
    assert client.get(f"/api/collections/{collection_id}/documents", headers=key).json()["_data"]["documents"] == []


def test_changed_embedding_model_is_409(client, key, model_name):
    collection_id = make_collection(client, key)
    add_docs(client, key, collection_id)
    model_name["value"] = "@cf/baai/bge-m3"
    assert "indexed with @cf/baai/bge-base-en-v1.5" in ask(client, key, collection_id, q="refund", expected=409)["detail"]
    ask(client, key, collection_id, q="refund", mode="KEYWORD")  # keywords don't involve vectors


def test_long_document_is_chunked(client, key, embedder):
    collection_id = make_collection(client, key)
    text = "\n\n".join(f"Paragraph {i}. " + "word " * 60 for i in range(20))
    document = client.post(f"/api/collections/{collection_id}/documents", json={"title": "Long", "text": text},
                           headers=key).json()["_data"]["document"]
    assert document["chunk_count"] > 1
    assert all(len(chunk) <= 1200 for chunk in embedder.calls[0])


@pytest.mark.parametrize("body", [{"q": ""}, {"q": "x", "top_k": 50}, {"q": "x", "mode": "FUZZY"}])
def test_query_validation(client, key, body):
    ask(client, key, make_collection(client, key), expected=422, **body)


def test_needs_an_api_key(client):
    assert client.get("/api/collections").status_code == 401


# --- Units ----------------------------------------------------------------------

def test_fts_query_is_safe():
    assert fts_query('refund" OR 1=1; DROP') == '"refund" OR "or" OR "drop"'
    assert fts_query("?!") is None


def test_chunking_keeps_order_and_overlaps():
    paragraphs = [f"Sentence number {i} is here." * 8 for i in range(6)]
    chunks = chunk_text("\n\n".join(paragraphs), size=500, overlap=100)
    assert len(chunks) > 1 and all(len(c) <= 500 for c in chunks)
    assert chunks[0].startswith("Sentence number 0")
    assert any(chunk.split()[0] != "Sentence" for chunk in chunks[1:])  # starts inside the previous one's tail


def test_chunking_splits_a_giant_word_run():
    chunks = chunk_text("x" * 3000, size=1000)
    assert all(len(c) <= 1000 for c in chunks)
