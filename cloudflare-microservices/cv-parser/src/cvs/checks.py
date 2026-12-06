"""
What Python decides about the LLM's answer. Three rules keep the service a
transcription tool rather than an evaluation of the candidate (EU AI Act
Art. 6(3): no profiling):

1. Default output only contains what the CV states. Headline, summary and
   skills the LLM can't show in the CV's own words are left out.
2. Processing warnings are about the extraction ("this date looks wrong;
   check it"), never about the person: no gaps, tenure, or "red flags".
3. Arithmetic over stated dates (experience totals) is opt-in, labelled as
   arithmetic, and never turned into seniority bands or thresholds.
"""
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from cvs.dates import month_index
from cvs.fields import CvFields, Job

EMAIL = re.compile(r"^[\w.+'-]+@[\w-]+(?:\.[\w-]+)+$")
SUMMARY_PREFIX_CHARS = 40

TOTALS_METHOD = ("Calendar months covered by the jobs' stated start and end dates, with overlapping jobs "
                 "counted once and ongoing jobs counted up to today. Part-time work is not weighted and "
                 "gaps are not counted or penalised. A job with a bare year counts January to December.")
TOTALS_NOTE = ("Arithmetic over candidate-stated dates, not an assessment of the candidate. Don't use it as "
               "the sole reason to reject anyone.")


def normalise(text: str) -> str:
    """For 'does the CV say this?': case, accents and punctuation ignored, whitespace collapsed."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w+#]+", " ", plain).split())


def _label(job: Job) -> str:
    if job.title and job.employer:
        return f"{job.title} at {job.employer}"
    return job.title or job.employer or "untitled"


def keep_stated(cv: CvFields, source: str) -> tuple[CvFields, list[str]]:
    """Drop headline, summary and skills that the CV doesn't contain in its own words."""
    text = normalise(source)
    warnings, update = [], {}

    if cv.headline and normalise(cv.headline) not in text:
        update["headline"] = None
        warnings.append("The headline wasn't found word for word in the CV, so it was left out.")
    if cv.summary and normalise(cv.summary)[:SUMMARY_PREFIX_CHARS] not in text:
        update["summary"] = None
        warnings.append("The summary wasn't found word for word in the CV, so it was left out.")

    stated, dropped = [], []
    for skill in cv.skills:
        quotes = [q for q in (skill.evidence, skill.name) if q]
        if any(normalise(q) and normalise(q) in text for q in quotes):
            stated.append(skill)
        else:
            dropped.append(skill.name)
    if dropped:
        update["skills"] = stated
        warnings.append(f"{len(dropped)} skill(s) weren't found in the CV's own words, so they were left out: "
                        + ", ".join(dropped[:10]) + ".")
    return (cv.model_copy(update=update) if update else cv), warnings


def processing_warnings(cv: CvFields, today: date) -> list[str]:
    """Problems with the extraction for a person to check. Nothing here describes the candidate."""
    now = today.year * 12 + today.month - 1
    warnings = []
    if not cv.is_cv:
        warnings.append("The text doesn't look like a CV.")
    if cv.email and not EMAIL.match(cv.email):
        warnings.append(f"The email address {cv.email!r} couldn't be read as a valid address; check the extraction.")

    for number, job in enumerate(cv.experience, start=1):
        if job.start and month_index(job.start, False) > now:
            warnings.append(f"Job {number} ({_label(job)}): the start date {job.start} is in the future; "
                            "check the extraction.")
        elif job.start and job.end and month_index(job.end, True) < month_index(job.start, False):
            warnings.append(f"Job {number} ({_label(job)}): the end date {job.end} is before the start date "
                            f"{job.start}; check the extraction.")
    for number, school in enumerate(cv.education, start=1):
        if school.start and school.end and month_index(school.end, True) < month_index(school.start, False):
            name = school.institution or school.qualification or "untitled"
            warnings.append(f"Education {number} ({name}): the end date {school.end} is before the start date "
                            f"{school.start}; check the extraction.")
    return warnings


def current_positions(cv: CvFields) -> list[str]:
    """Every job the CV states as ongoing; people can hold several at once."""
    return [_label(job) for job in cv.experience if job.current]


def _span(job: Job, now: int) -> Optional[tuple[int, int]]:
    if not job.start:
        return None
    start = month_index(job.start, end=False)
    if start > now:
        return None
    if job.current:
        end = now
    elif job.end:
        end = min(month_index(job.end, end=True), now)
    else:
        end = month_index(job.start, end=True)  # a single date: that month (or that year)
    return (start, end) if end >= start else None


def _merged_months(spans: list[tuple[int, int]]) -> int:
    total, current = 0, None
    for start, end in sorted(spans):
        if current and start <= current[1] + 1:
            current = (current[0], max(current[1], end))
            continue
        if current:
            total += current[1] - current[0] + 1
        current = (start, end)
    if current:
        total += current[1] - current[0] + 1
    return total


@dataclass
class Totals:
    total_months: int
    per_role_months: list[Optional[int]] = field(default_factory=list)


def experience_totals(cv: CvFields, today: date) -> Totals:
    now = today.year * 12 + today.month - 1
    spans = [_span(job, now) for job in cv.experience]
    return Totals(
        total_months=_merged_months([s for s in spans if s]),
        per_role_months=[(s[1] - s[0] + 1) if s else None for s in spans],
    )


def overlapping_roles(cv: CvFields, today: date) -> list[str]:
    """Document fact: which stated date ranges overlap. Concurrent jobs are normal; this is not a judgement."""
    now = today.year * 12 + today.month - 1
    spans = [_span(job, now) for job in cv.experience]
    facts = []
    for i, first in enumerate(spans):
        for j in range(i + 1, len(spans)):
            second = spans[j]
            if first and second and first[0] <= second[1] and second[0] <= first[1]:
                start, end = max(first[0], second[0]), min(first[1], second[1])
                facts.append(f"Jobs {i + 1} and {j + 1} have overlapping dates "
                             f"({start // 12}-{start % 12 + 1:02d} to {end // 12}-{end % 12 + 1:02d}).")
    return facts
