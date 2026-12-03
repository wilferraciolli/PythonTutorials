from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime


class CollectionModel(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    owner_key_id: str
    embedding_model: Optional[str] = None
    created_date: UtcDateTime


class DocumentModel(BaseModel):
    id: str
    collection_id: str
    title: str
    source_url: Optional[str] = None
    char_count: int
    chunk_count: int
    created_date: UtcDateTime


class ChunkModel(BaseModel):
    """A chunk with its document's title, as searches return it."""
    id: str
    document_id: str
    position: int
    text: str
    document_title: str
    source_url: Optional[str] = None
