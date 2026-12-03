from fastapi import APIRouter, Depends, Request, Response
from wiltech_labs_ai import DatabaseVectorStore, get_embedder, get_fallback_ai
from wiltech_labs_auth import ServiceCaller, require_api_key
from wiltech_labs_core import get_database

from search.schemas import (
    CollectionCreateRequest, CollectionListResponse, CollectionResponse, DocumentCreateRequest, DocumentListResponse,
    DocumentResponse, QueryRequest, QueryResponse,
)
from search.search_repository import SearchRepository
from search.search_service import SearchService

SCOPE_READ, SCOPE_WRITE = "search:read", "search:write"
DEFAULT_PROVIDERS = ("groq", "cloudflare")

router = APIRouter(prefix="/collections", tags=["semantic search"])


def get_search_service(request: Request) -> SearchService:
    db = get_database(request)
    embed, model = get_embedder(request)  # Workers AI bge by default; EMBEDDING_PROVIDER=local for Ollama
    return SearchService(SearchRepository(db), DatabaseVectorStore(db, "chunk"), embed, model,
                         lambda: get_fallback_ai(request, DEFAULT_PROVIDERS))


@router.post("", status_code=201)
async def create_collection(body: CollectionCreateRequest, caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
                            service: SearchService = Depends(get_search_service)) -> CollectionResponse:
    return service.build_collection_response(await service.create_collection(body, caller))


@router.get("")
async def list_collections(caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
                           service: SearchService = Depends(get_search_service)) -> CollectionListResponse:
    return service.build_collection_list_response(await service.list_collections(caller))


@router.get("/{collection_id}")
async def get_collection(collection_id: str, caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
                         service: SearchService = Depends(get_search_service)) -> CollectionResponse:
    return service.build_collection_response(await service.get_collection(collection_id, caller))


@router.delete("/{collection_id}", status_code=204)
async def delete_collection(collection_id: str, caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
                            service: SearchService = Depends(get_search_service)) -> Response:
    await service.delete_collection(collection_id, caller)
    return Response(status_code=204)


@router.post("/{collection_id}/documents", status_code=201)
async def add_document(collection_id: str, body: DocumentCreateRequest,
                       caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
                       service: SearchService = Depends(get_search_service)) -> DocumentResponse:
    """Splits the text into chunks, embeds them and indexes them for keyword search."""
    return service.build_document_response(await service.add_document(collection_id, body, caller))


@router.get("/{collection_id}/documents")
async def list_documents(collection_id: str, caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
                         service: SearchService = Depends(get_search_service)) -> DocumentListResponse:
    return service.build_document_list_response(await service.list_documents(collection_id, caller))


@router.delete("/{collection_id}/documents/{document_id}", status_code=204)
async def delete_document(collection_id: str, document_id: str,
                          caller: ServiceCaller = Depends(require_api_key(SCOPE_WRITE)),
                          service: SearchService = Depends(get_search_service)) -> Response:
    await service.delete_document(collection_id, document_id, caller)
    return Response(status_code=204)


@router.post("/{collection_id}/queries")
async def query(collection_id: str, body: QueryRequest, caller: ServiceCaller = Depends(require_api_key(SCOPE_READ)),
                service: SearchService = Depends(get_search_service)) -> QueryResponse:
    """The passages that best match `q`, and with `answer: true` an answer that cites them."""
    return service.build_query_response(await service.query(collection_id, body, caller))
