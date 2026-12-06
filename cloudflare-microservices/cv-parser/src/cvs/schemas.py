from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from cvs.fields import CvFields
from cvs.redaction import RedactProfile


class ExperienceTotalsDTO(BaseModel):
    """Only with `experience_totals=true`. Arithmetic over stated dates, never an assessment."""
    total_months: int = Field(description="Months covered by the dated jobs, overlaps counted once, up to today")
    total_years: float
    per_role_months: list[Optional[int]] = Field(
        description="Months for each job in `fields.experience`, in the same order; null when it has no usable dates")
    method: str
    note: str


class DocumentChecksDTO(BaseModel):
    """Only with `document_checks=true`. Facts about the document, not judgements about the candidate."""
    hidden_text_runs: Optional[int] = Field(
        None, description="DOCX only: pieces of hidden or 2pt-and-smaller text, left out before reading")
    white_text_runs: Optional[int] = Field(
        None, description="DOCX only: pieces of white text, kept (they can be legitimate on a coloured background)")
    zero_width_characters: int = Field(description="Invisible characters removed before reading")
    instruction_like: list[str] = Field(description="Lines of the CV that address an AI, shortened")
    overlapping_dates: list[str] = Field(description="Jobs whose stated dates overlap; holding jobs at once is normal")


class RedactionDTO(BaseModel):
    profile: RedactProfile
    mask_sensitive: bool
    removed: list[str] = Field(description="What was removed or replaced, so a reviewer can see what happened")


class CvDTO(BaseModel):
    id: str = Field(description="Identifies this answer in logs; the CV itself is not stored")
    fields: CvFields
    current_positions: list[str] = Field(description="Jobs the CV states as ongoing, as 'title at employer'")
    validated: bool = Field(description="True when `processing_warnings` is empty")
    processing_warnings: list[str] = Field(
        description="Problems with the extraction for a person to check; never about the candidate")
    experience_totals: Optional[ExperienceTotalsDTO] = None
    document_checks: Optional[DocumentChecksDTO] = None
    redaction: RedactionDTO
    text_source: str = Field(description="TEXT, FILE:TEXT, DOCX, or OCR:<provider> for PDFs and images")
    text_chars: int
    provider: str
    model: str
    created_date: UtcTimestamp


CvResponse = ApiResponse[CvDTO, NoMetadata]
