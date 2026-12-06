from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_ai import get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_config

from cvs.cv_service import CvService
from cvs.ocr_client import OcrClient
from cvs.schemas import CvResponse

router = APIRouter(prefix="/cvs", tags=["cvs"])

SCOPE_PARSE = "cvs:parse"
DEFAULT_PROVIDERS = ("groq", "cloudflare")
MAX_FILE_BYTES = 10 * 1024 * 1024


def get_cv_service(request: Request) -> CvService:
    def ocr() -> Optional[OcrClient]:
        url, key = get_config(request, "OCR_SERVICE_URL"), get_config(request, "OCR_SERVICE_API_KEY")
        return OcrClient(url, key) if url and key else None

    return CvService(lambda: get_fallback_ai(request, DEFAULT_PROVIDERS), ocr)


@router.post("", dependencies=[Depends(require_api_key(SCOPE_PARSE))])
async def parse_cv(
        file: Annotated[Optional[UploadFile], File(
            description="DOCX, PDF, image, or .txt/.md. PDFs and images are read by the OCR service")] = None,
        text: Annotated[Optional[str], Form(description="The CV's text, instead of a file")] = None,
        anonymise: Annotated[bool, Form(
            description="Remove name, contact details and links, for blind screening")] = False,
        service: CvService = Depends(get_cv_service),
) -> CvResponse:
    """A CV as structured JSON: contact, experience, education, skills, languages. Nothing is stored."""
    upload = None
    if file is not None:
        content = await file.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise InvalidInputError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.")
        upload = (file.filename or "upload", file.content_type or "application/octet-stream", content)
    return service.build_response(await service.parse(text, upload, anonymise))
