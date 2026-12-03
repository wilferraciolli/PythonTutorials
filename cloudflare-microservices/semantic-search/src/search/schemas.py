from enum import Enum
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, Field
from wiltech_labs_rest import ApiResponse, LinkedResource, NoMetadata, UtcTimestamp


def _web_url(value: Optional[str]) -> Optional[str]:
    if value is not None and not value.startswith(("http://", "https://")):
        raise ValueError("must start with http:// or https://")
    return value


MAX_DOCUMENT_CHARS = 200_000


class SearchMode(str, Enum):
    HYBRID = "HYBRID"    # meaning and exact words, fused (reciprocal rank fusion)
    VECTOR = "VECTOR"    # meaning only
    KEYWORD = "KEYWORD"  # exact words only (BM25)


class CollectionCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class DocumentCreateRequest(BaseModel):
    """Plain text or Markdown (e.g. from the Doc → Markdown service)."""
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=MAX_DOCUMENT_CHARS)
    source_url: Annotated[Optional[str], Field(None, max_length=2048), AfterValidator(_web_url)] = None


class QueryRequest(BaseModel):
    q: str = Field(min_length=1, max_length=1000)
    top_k: int = Field(5, ge=1, le=20)
    mode: SearchMode = SearchMode.HYBRID
    answer: bool = Field(False, description="Also write an answer from the passages found, with citations")


class CollectionDTO(LinkedResource):
    id: str
    name: str
    description: Optional[str] = None
    embedding_model: Optional[str] = None
    documents: int
    chunks: int
    created_date: UtcTimestamp


class DocumentDTO(LinkedResource):
    id: str
    collection_id: str
    title: str
    source_url: Optional[str] = None
    char_count: int
    chunk_count: int
    created_date: UtcTimestamp


class PassageDTO(BaseModel):
    rank: int
    chunk_id: str
    document_id: str
    document_title: str
    source_url: Optional[str] = None
    text: str
    score: float = Field(description="Cosine similarity (VECTOR), fused rank score (HYBRID) or BM25 rank (KEYWORD)")


class AnswerDTO(BaseModel):
    text: str
    citations: list[int] = Field(description="Ranks of the passages the answer cites, e.g. [1, 3]")
    provider: str
    model: str


class QueryResultDTO(BaseModel):
    q: str
    mode: SearchMode
    passages: list[PassageDTO]
    answer: Optional[AnswerDTO] = None


CollectionResponse = ApiResponse[CollectionDTO, NoMetadata]
CollectionListResponse = ApiResponse[list[CollectionDTO], NoMetadata]
DocumentResponse = ApiResponse[DocumentDTO, NoMetadata]
DocumentListResponse = ApiResponse[list[DocumentDTO], NoMetadata]
QueryResponse = ApiResponse[QueryResultDTO, NoMetadata]
