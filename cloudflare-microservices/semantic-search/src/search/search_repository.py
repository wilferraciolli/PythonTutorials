import re
from datetime import datetime
from typing import Optional, Sequence

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from search.models import ChunkModel, CollectionModel, DocumentModel

# D1 allows at most 100 bound parameters per statement.
MAX_PARAMS = 90
_WORD = re.compile(r"\w+", re.UNICODE)


def fts_query(text: str) -> Optional[str]:
    """User text -> a safe FTS5 query: every word quoted, any of them may match. None if no words."""
    words = list(dict.fromkeys(word.lower() for word in _WORD.findall(text) if len(word) > 1))[:20]
    return " OR ".join(f'"{word}"' for word in words) or None


class SearchRepository:
    """SQL for collections, documents, chunks and the FTS5 index. Vectors live in DatabaseVectorStore."""

    def __init__(self, db: Database) -> None:
        self.db = db

    # --- collections ---------------------------------------------------------

    async def create_collection(self, collection: CollectionModel) -> CollectionModel:
        await self.db.execute(
            "INSERT INTO collections (id, name, description, owner_key_id, embedding_model, created_date) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (collection.id, collection.name, collection.description, collection.owner_key_id,
             collection.embedding_model, to_db_datetime(collection.created_date)))
        return collection

    async def get_collection(self, collection_id: str) -> Optional[CollectionModel]:
        row = await self.db.fetch_one("SELECT * FROM collections WHERE id = ?", (collection_id,))
        return CollectionModel(**row) if row else None

    async def list_collections(self, owner_key_id: str) -> list[CollectionModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM collections WHERE owner_key_id = ? ORDER BY name", (owner_key_id,))
        return [CollectionModel(**row) for row in rows]

    async def set_embedding_model(self, collection_id: str, model: str) -> None:
        await self.db.execute(
            "UPDATE collections SET embedding_model = ? WHERE id = ? AND embedding_model IS NULL",
            (model, collection_id))

    async def delete_collection(self, collection_id: str) -> None:
        await self.db.batch([
            ("DELETE FROM chunks_fts WHERE collection_id = ?", (collection_id,)),
            ("DELETE FROM resource_embeddings WHERE resource_type = 'chunk' AND user_id = ?", (collection_id,)),
            ("DELETE FROM chunks WHERE collection_id = ?", (collection_id,)),
            ("DELETE FROM documents WHERE collection_id = ?", (collection_id,)),
            ("DELETE FROM collections WHERE id = ?", (collection_id,)),
        ])

    async def counts(self, collection_id: str) -> tuple[int, int]:
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS documents, COALESCE(SUM(chunk_count), 0) AS chunks FROM documents "
            "WHERE collection_id = ?", (collection_id,))
        return row["documents"], row["chunks"]

    # --- documents and chunks ------------------------------------------------

    async def add_document(self, document: DocumentModel, chunks: Sequence[tuple[str, str]]) -> DocumentModel:
        """The document, its chunks and their FTS rows in one batch. `chunks` is (id, text) in order."""
        statements = [(
            "INSERT INTO documents (id, collection_id, title, source_url, char_count, chunk_count, created_date) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (document.id, document.collection_id, document.title, document.source_url, document.char_count,
             document.chunk_count, to_db_datetime(document.created_date)),
        )]
        for position, (chunk_id, text) in enumerate(chunks):
            statements.append(("INSERT INTO chunks (id, document_id, collection_id, position, text) VALUES (?, ?, ?, ?, ?)",
                               (chunk_id, document.id, document.collection_id, position, text)))
            statements.append(("INSERT INTO chunks_fts (text, chunk_id, collection_id) VALUES (?, ?, ?)",
                               (text, chunk_id, document.collection_id)))
        await self.db.batch(statements)
        return document

    async def get_document(self, document_id: str) -> Optional[DocumentModel]:
        row = await self.db.fetch_one("SELECT * FROM documents WHERE id = ?", (document_id,))
        return DocumentModel(**row) if row else None

    async def list_documents(self, collection_id: str) -> list[DocumentModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM documents WHERE collection_id = ? ORDER BY created_date DESC, id", (collection_id,))
        return [DocumentModel(**row) for row in rows]

    async def chunk_ids(self, document_id: str) -> list[str]:
        rows = await self.db.fetch_all("SELECT id FROM chunks WHERE document_id = ?", (document_id,))
        return [row["id"] for row in rows]

    async def delete_document(self, document_id: str, chunk_ids: Sequence[str]) -> None:
        statements = [("DELETE FROM chunks_fts WHERE chunk_id = ?", (chunk_id,)) for chunk_id in chunk_ids]
        statements += [("DELETE FROM chunks WHERE document_id = ?", (document_id,)),
                       ("DELETE FROM documents WHERE id = ?", (document_id,))]
        await self.db.batch(statements)

    async def chunks_by_ids(self, chunk_ids: Sequence[str]) -> dict[str, ChunkModel]:
        found: dict[str, ChunkModel] = {}
        ids = list(chunk_ids)
        for start in range(0, len(ids), MAX_PARAMS):
            part = ids[start:start + MAX_PARAMS]
            rows = await self.db.fetch_all(
                "SELECT c.id, c.document_id, c.position, c.text, d.title AS document_title, d.source_url "
                f"FROM chunks c JOIN documents d ON d.id = c.document_id WHERE c.id IN ({', '.join('?' * len(part))})",
                tuple(part))
            found.update({row["id"]: ChunkModel(**row) for row in rows})
        return found

    async def keyword_search(self, collection_id: str, query: str, limit: int) -> list[str]:
        """Chunk ids ranked by BM25, best first."""
        match = fts_query(query)
        if match is None:
            return []
        rows = await self.db.fetch_all(
            "SELECT chunk_id FROM chunks_fts WHERE chunks_fts MATCH ? AND collection_id = ? "
            "ORDER BY bm25(chunks_fts) LIMIT ?", (match, collection_id, limit))
        return [row["chunk_id"] for row in rows]
