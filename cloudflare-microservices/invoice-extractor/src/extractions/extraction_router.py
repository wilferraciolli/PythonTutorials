from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_ai import get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_config

from extractions.enums import DocumentKind
from extractions.extraction_service import ExtractionService
from extractions.ocr_client import OcrClient
from extractions.schemas import ExtractionResponse, KindListResponse

router = APIRouter(prefix="/extractions", tags=["extractions"])

SCOPE_EXTRACT = "extractions:create"
DEFAULT_PROVIDERS = ("groq", "cloudflare")
MAX_FILE_BYTES = 15 * 1024 * 1024


def get_extraction_service(request: Request) -> ExtractionService:
    def ocr() -> Optional[OcrClient]:
        url, key = get_config(request, "OCR_SERVICE_URL"), get_config(request, "OCR_SERVICE_API_KEY")
        return OcrClient(url, key) if url and key else None

    return ExtractionService(lambda: get_fallback_ai(request, DEFAULT_PROVIDERS), ocr)


@router.post("", dependencies=[Depends(require_api_key(SCOPE_EXTRACT))])
async def create_extraction(
        kind: Annotated[DocumentKind, Form()] = DocumentKind.INVOICE,
        file: Annotated[Optional[UploadFile], File(description="PDF or image; read by the OCR service")] = None,
        text: Annotated[Optional[str], Form(description="The document's text, instead of a file")] = None,
        custom_fields: Annotated[Optional[str], Form(
            description='kind=CUSTOM only: JSON like {"policy_number": "string", "renewal": "date"}')] = None,
        service: ExtractionService = Depends(get_extraction_service),
) -> ExtractionResponse:
    """Structured fields from an invoice, receipt, business card, or fields you name."""
    upload = None
    if file is not None:
        content = await file.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise InvalidInputError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.")
        upload = (file.filename or "upload", file.content_type or "application/octet-stream", content)
    return service.build_response(await service.extract(kind, custom_fields, text, upload))


@router.get("/kinds")
async def list_kinds(service: ExtractionService = Depends(get_extraction_service)) -> KindListResponse:
    """The document kinds and the fields each returns. Public."""
    return service.build_kinds_response()
