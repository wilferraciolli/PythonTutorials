from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from wiltech_labs_ai import get_fallback_ai
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_config

from cvs.cv_service import CvService, ParseOptions
from cvs.ocr_client import OcrClient
from cvs.redaction import RedactProfile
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
        redact: Annotated[RedactProfile, Form(
            description="Pseudonymise for blind screening and data minimisation: MINIMAL (name, contact details, "
                        "links, personal details), NAME_BLIND (+ location), AGE_BLIND (+ education dates), "
                        "DE (as AGE_BLIND), BR (+ CPF and RG numbers). The result is still personal data")] =
        RedactProfile.NONE,
        mask_sensitive: Annotated[bool, Form(
            description="Replace sentences about health, religion, union membership or sexual orientation "
                        "(GDPR Art. 9, LGPD Art. 11) with [sensitive: <category>]. Best effort")] = False,
        experience_totals: Annotated[bool, Form(
            description="Add months of experience worked out from the stated dates. Arithmetic, not an "
                        "assessment: don't use it as the sole reason to reject anyone")] = False,
        document_checks: Annotated[bool, Form(
            description="Add facts about the document: hidden or white DOCX text, invisible characters, lines "
                        "addressed to an AI, overlapping job dates")] = False,
        service: CvService = Depends(get_cv_service),
) -> CvResponse:
    """A CV as structured JSON: contact, experience, education, skills, languages. Nothing is stored."""
    upload = None
    if file is not None:
        content = await file.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise InvalidInputError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.")
        upload = (file.filename or "upload", file.content_type or "application/octet-stream", content)
    options = ParseOptions(redact=redact, mask_sensitive=mask_sensitive,
                           experience_totals=experience_totals, document_checks=document_checks)
    return service.build_response(await service.parse(text, upload, options))
