"""
anonymise=true: remove who the candidate is, for blind screening. Contact
fields are emptied, and the free text (headline, summary, job descriptions)
has emails, links, phone numbers and the candidate's name replaced.

Best effort: it can't know every way a CV identifies someone (a unique
employer, a photo caption), so it is a help for reviewers, not a guarantee.
"""
import re
from typing import Optional

from cvs.fields import CvFields

EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github|gitlab)\.com/\S+", re.IGNORECASE)
PHONE_CANDIDATE = re.compile(r"(?<![\w+])\+?\(?\d[\d\s().-]{6,}\d(?!\w)")
MIN_PHONE_DIGITS = 9  # fewer is a year range ("2019 - 2021") or similar, not a phone number


def _phone(match: re.Match) -> str:
    digits = sum(c.isdigit() for c in match[0])
    return "[phone]" if digits >= MIN_PHONE_DIGITS else match[0]


def anonymise(cv: CvFields) -> CvFields:
    name_parts = [part for part in re.split(r"\s+", cv.name or "") if len(part) >= 3]

    def scrub(text: Optional[str]) -> Optional[str]:
        if text is None:
            return None
        text = EMAIL.sub("[email]", text)
        text = URL.sub("[link]", text)
        text = PHONE_CANDIDATE.sub(_phone, text)
        if cv.name:
            text = re.sub(re.escape(cv.name.strip()), "[name]", text, flags=re.IGNORECASE)
        for part in name_parts:
            text = re.sub(rf"(?<!\w){re.escape(part)}(?!\w)", "[name]", text, flags=re.IGNORECASE)
        return text

    jobs = [job.model_copy(update={"description": scrub(job.description),
                                   "highlights": [scrub(item) for item in job.highlights]})
            for job in cv.experience]
    return cv.model_copy(update={
        "name": None, "email": None, "phone": None, "location": None, "links": [],
        "headline": scrub(cv.headline), "summary": scrub(cv.summary), "experience": jobs,
    })
