"""
Checks and figures computed in Python, not asked of the LLM: models read dates
well but add up years of experience badly, especially with overlapping jobs.
Nothing is "corrected"; problems are listed for a person to review.

There is no scoring, ranking or judging of the candidate here, on purpose: AI
that evaluates or filters job applicants is high-risk under the EU AI Act
(Annex III, point 4). This service only reads what the CV says.
"""
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from cvs.dates import month_index
from cvs.fields import CvFields, Job

EMAIL = re.compile(r"^[\w.+'-]+@[\w-]+(?:\.[\w-]+)+$")


@dataclass
class Review:
    total_months: int = 0
    current_role: Optional[str] = None
    issues: list[str] = field(default_factory=list)


def _label(job: Job) -> str:
    if job.title and job.employer:
        return f"{job.title} at {job.employer}"
    return job.title or job.employer or "untitled"


def _merged_months(spans: list[tuple[int, int]]) -> int:
    """Months covered by possibly overlapping [start, end] spans, counting both ends."""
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


def review(cv: CvFields, today: date) -> Review:
    result = Review()
    now = today.year * 12 + today.month - 1

    if not cv.is_cv:
        result.issues.append("This doesn't look like a CV.")
    if cv.email and not EMAIL.match(cv.email):
        result.issues.append(f"The email address {cv.email!r} doesn't look valid.")

    spans = []
    for number, job in enumerate(cv.experience, start=1):
        if job.current and result.current_role is None:
            result.current_role = _label(job)
        if not job.start:
            continue
        start = month_index(job.start, end=False)
        if start > now:
            result.issues.append(f"Job {number} ({_label(job)}) starts {job.start}, which is in the future.")
            continue
        if job.current:
            end = now
        elif job.end:
            end = min(month_index(job.end, end=True), now)
        else:
            end = month_index(job.start, end=True)  # a single date: count that month (or that year)
        if end < start:
            result.issues.append(f"Job {number} ({_label(job)}) ends {job.end} before it starts {job.start}.")
            continue
        spans.append((start, end))
    result.total_months = _merged_months(spans)

    for number, school in enumerate(cv.education, start=1):
        if school.start and school.end and month_index(school.end, True) < month_index(school.start, False):
            name = school.institution or school.qualification or "untitled"
            result.issues.append(f"Education {number} ({name}) ends {school.end} before it starts {school.start}.")
    return result
