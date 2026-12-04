from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp

from cvs.fields import CvFields


class ExperienceDTO(BaseModel):
    total_months: int = Field(description="Months covered by the dated jobs, overlaps counted once, up to today")
    total_years: float
    current_role: Optional[str] = Field(None, description="The first ongoing job, as 'title at employer'")


class CvDTO(BaseModel):
    id: str = Field(description="Identifies this answer in logs; the CV itself is not stored")
    fields: CvFields
    experience: ExperienceDTO
    validated: bool = Field(description="True when nothing in `issues` needs a look")
    issues: list[str] = Field(description="Dates or details that don't make sense, for a person to review")
    anonymised: bool
    text_source: str = Field(description="TEXT, FILE:TEXT, DOCX, or OCR:<provider> for PDFs and images")
    text_chars: int
    provider: str
    model: str
    created_date: UtcTimestamp


CvResponse = ApiResponse[CvDTO, NoMetadata]
