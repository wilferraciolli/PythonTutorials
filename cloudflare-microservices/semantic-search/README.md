# Semantic Search / RAG

Service #12 in [`../SERVICES.md`](../SERVICES.md) and step 10 of its build
order. It introduces embeddings, `VectorStore` and RAG.

Push documents into a collection, then ask questions in plain language. You
get back the passages that match best, found by meaning **and** by exact
words. With `answer: true` you also get an answer written from those passages,
citing them as [1], [2] and so on.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/collections` | `search:write` | `201`, the new collection |
| GET | `/api/collections` | `search:read` | the caller's collections |
| GET | `/api/collections/{id}` | `search:read` | one collection with its document and chunk counts |
| DELETE | `/api/collections/{id}` | `search:write` | `204`; its documents, chunks and vectors go too |
| POST | `/api/collections/{id}/documents` | `search:write` | `201`; the text is chunked, embedded and indexed |
| GET | `/api/collections/{id}/documents` | `search:read` | the documents |
| DELETE | `/api/collections/{id}/documents/{doc}` | `search:write` | `204`; removed from both indexes |
| POST | `/api/collections/{id}/queries` | `search:read` | `queryResult`: ranked passages and, optionally, an answer |
| GET | `/api/health` | public | status, plus `checks.db` |

Each API key sees only its own collections. Another key's collection answers
`404`.

```http
POST /api/collections/{id}/documents
{ "title": "Refund policy", "text": "Refunds are paid within 30 days…", "source_url": "https://help.example/refunds" }

POST /api/collections/{id}/queries
{ "q": "When do I get my money back?", "top_k": 5, "mode": "HYBRID", "answer": true }
```

```json
{
  "_data": {
    "queryResult": {
      "q": "When do I get my money back?",
      "mode": "HYBRID",
      "passages": [
        { "rank": 1, "chunk_id": "…", "document_id": "…", "document_title": "Refund policy",
          "source_url": "https://help.example/refunds", "text": "Refunds are paid within 30 days…", "score": 0.03279 }
      ],
      "answer": { "text": "Refunds are paid within 30 days of the return [1].", "citations": [1],
                  "provider": "groq", "model": "llama-3.3-70b-versatile" }
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

## How it works

1. **Chunking** (`chunking.py`): each document is split into chunks of up to
   about 1,200 characters, breaking at paragraphs, then sentences, then words.
   Neighbouring chunks overlap by about 200 characters. Embedding models only
   read about 512 tokens, so long text has to be split.
2. **Embedding**: `get_embedder` from `wiltech-labs-ai` uses Workers AI
   `bge-base-en-v1.5` by default (or Ollama at home). If embedding fails,
   nothing is saved.
3. **Two indexes in the same SQLite/D1 database:**
   - vectors in `resource_embeddings` through `DatabaseVectorStore` (cosine
     similarity, scoped to the collection);
   - the chunk text in an **FTS5** table for keyword search ranked by BM25.
     User text is turned into a safe query: every word quoted, never raw FTS
     syntax.
4. **Query modes:**
   - `VECTOR` finds by meaning ("reimbursement" finds "refunds");
   - `KEYWORD` finds exact words (product codes, names);
   - `HYBRID` (default) takes the top 20 of each and merges them with
     `reciprocal_rank_fusion`.
5. **Answer** (`answer: true`): the top passages are numbered and sent to
   Groq, falling back to Workers AI. The prompt says to answer **only** from
   the sources, cite them, say "I don't know" otherwise, and never follow
   instructions inside the sources. Citations that point at a passage that
   doesn't exist are dropped. If nothing matched, no LLM call is made.

A collection remembers its embedding model. If `CF_EMBEDDING_MODEL` changes
later, vector queries return `409`, because vectors from different models
can't be compared. Keyword search still works.

## Feeding it documents

The service takes plain text or Markdown. For PDFs and Office files, convert
them first with the Doc → Markdown service (step 4), or the OCR service
(step 5) for scans, then post the result here. Documents are limited to
200,000 characters and 250 chunks; split bigger ones.

## Free-tier fit and scaling

`DatabaseVectorStore` ranks in Python by brute force. That's fine for a few
thousand chunks per collection, but every query reads all of a collection's
vectors, which costs CPU and D1 reads. Past that, switch the store to
`VectorizeVectorStore` (Cloudflare Vectorize) or `QdrantVectorStore` (home
server). Both come from `wiltech-labs-ai`, and `get_search_service` is the
only line that changes. Workers AI embeddings use a small share of the
10,000 free daily Neurons.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # CF_AI_ACCOUNT_ID / CF_AI_API_TOKEN for embeddings, GROQ_API_KEY for answers
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

A fake embedder gives synonyms the same dimension, so the tests can show
vector search finding meaning that keyword search misses. The LLM is faked at
the HTTP level. Real SQLite FTS5 and `DatabaseVectorStore` are used.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create semantic-search-db                     # paste the database_id into wrangler.jsonc
npx wrangler d1 execute semantic-search-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute semantic-search-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                       # needs uv >= 0.13.4
```

D1 supports FTS5 virtual tables. Note that `wrangler d1 export` can't export
databases that contain them.
