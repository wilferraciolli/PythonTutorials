"""
Redaction for blind screening and data minimisation (GDPR Art. 5(1)(c),
LGPD Art. 6(III)). This is pseudonymisation, not anonymisation: the result is
still personal data, and a CV can identify someone in ways no rule can catch.
Every change is listed in the response's `redaction.removed`, so a reviewer
can see what happened.

Profiles, each including the one before it:

- MINIMAL: name, email, phone and links removed. Free text has emails,
  links, phone numbers, the name, and personal details (date of birth, age,
  marital status, nationality) replaced.
- NAME_BLIND (UK name-blind hiring): also the location.
- AGE_BLIND: also education dates, which reveal age.
- DE: same as AGE_BLIND (photos are never extracted in any mode).
- BR: AGE_BLIND plus CPF and RG numbers in free text.

`mask_sensitive` (any profile, or none) replaces whole sentences that mention
special-category data (GDPR Art. 9, LGPD Art. 11: health, religion,
union membership, sexual orientation) with "[sensitive: <category>]".
Keyword-based and best effort.
"""
import re
from collections import Counter
from enum import Enum
from typing import Callable, Optional

from cvs.fields import CvFields


class RedactProfile(str, Enum):
    NONE = "NONE"
    MINIMAL = "MINIMAL"
    NAME_BLIND = "NAME_BLIND"
    AGE_BLIND = "AGE_BLIND"
    DE = "DE"
    BR = "BR"


LEVEL = {RedactProfile.NONE: 0, RedactProfile.MINIMAL: 1, RedactProfile.NAME_BLIND: 2,
         RedactProfile.AGE_BLIND: 3, RedactProfile.DE: 3, RedactProfile.BR: 3}

EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github|gitlab)\.com/\S+", re.IGNORECASE)
PHONE_CANDIDATE = re.compile(r"(?<![\w+])\+?\(?\d[\d\s().-]{6,}\d(?!\w)")
MIN_PHONE_DIGITS = 9  # fewer is a year range ("2019 - 2021") or similar
CPF = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
RG = re.compile(r"\bRG\s*(?:n[º°o.]\s*)?:?\s*[\d.\-xX]{5,}", re.IGNORECASE)

# Personal details: the phrase up to the end of its clause.
PERSONAL = re.compile(
    r"(?:\b(?:date of birth|d\.o\.b\.?|dob|born (?:on|in)|marital status|nationality|citizenship|married|"
    r"data de nascimento|nascid[oa] em|estado civil|casad[oa]|solteir[oa]|divorciad[oa]|nacionalidade|"
    r"naturalidade|geburtsdatum|geboren|familienstand|verheiratet|ledig|staatsangeh\w*|"
    r"ημερομηνία γέννησης|γεννήθηκα|οικογενειακή κατάσταση|έγγαμος|έγγαμη|άγαμος|άγαμη|υπηκοότητα|"
    r"εθνικότητα)\b|\b(?:aged \d{2}|\d{2} (?:years old|anos de idade|anos|jahre alt|jahre|ετών))\b)"
    r"[^.;\n|]*",
    re.IGNORECASE)

SENSITIVE = {
    "health": r"disabilit\w*|disabled|diagnos\w*|illness|cancer|pregnan\w*|mental health|depression|anxiety|"
              r"chronic|wheelchair|hiv|diabet\w*|autis\w*|adhd|dyslexi\w*|sick leave|medical leave|"
              r"defici[eê]ncia|pcd|doen[cç]a|gravidez|gr[aá]vida|licen[cç]a m[eé]dica|c[aâ]ncer|depress[aã]o|"
              r"ansiedade|tdah|αναπηρ\w*|ασθένει\w*|εγκυμοσύν\w*|behinderung|schwerbehindert\w*|krankheit|"
              r"schwangerschaft",
    "religion": r"church|mosque|synagogue|religio\w*|christianity|muslim|islam\w*|jewish|judaism|hindu\w*|"
                r"catholic\w*|evangelical|igreja|cat[oó]lic\w*|evang[eé]lic\w*|crist[aã]o|mu[cç]ulman\w*|judeu|"
                r"εκκλησ\w*|θρησκ\w*|ορθόδοξ\w*|kirche|katholisch|evangelisch",
    "trade union": r"trade union|union representative|shop steward|sindicat\w*|sindical|συνδικ\w*|"
                   r"gewerkschaft\w*|betriebsrat",
    "sexual orientation": r"lgbt\w*\+?|gay|lesbian|bisexual|transgender|homossexual|bissexual|ομοφυλ\w*",
}
SENSITIVE_RE = {category: re.compile(rf"(?<!\w)(?:{pattern})(?!\w)", re.IGNORECASE)
                for category, pattern in SENSITIVE.items()}
SENTENCE_SPLIT = re.compile(r"(?<=[.!?;])\s+|\n")


def _count(counter: Counter, label: str) -> Callable[[re.Match], str]:
    def replace(match: re.Match) -> str:
        counter[label] += 1
        return f"[{label}]"
    return replace


def _mask_sensitive(text: str, counter: Counter) -> str:
    parts = []
    for sentence in SENTENCE_SPLIT.split(text):
        category = next((c for c, pattern in SENSITIVE_RE.items() if pattern.search(sentence)), None)
        if category:
            counter[f"sensitive: {category}"] += 1
            parts.append(f"[sensitive: {category}]")
        else:
            parts.append(sentence)
    joiner = "\n" if "\n" in text else " "
    return joiner.join(parts)


def redact(cv: CvFields, profile: RedactProfile, mask_sensitive: bool) -> tuple[CvFields, list[str]]:
    """The redacted CV and a list of what was removed or replaced."""
    level = LEVEL[profile]
    if level == 0 and not mask_sensitive:
        return cv, []

    removed: list[str] = []
    counter: Counter = Counter()
    name_parts = [part for part in re.split(r"\s+", cv.name or "") if len(part) >= 3]

    def phone(match: re.Match) -> str:
        if sum(c.isdigit() for c in match[0]) < MIN_PHONE_DIGITS:
            return match[0]
        counter["phone"] += 1
        return "[phone]"

    def scrub(text: Optional[str]) -> Optional[str]:
        if text is None:
            return None
        if mask_sensitive:
            text = _mask_sensitive(text, counter)
        if level >= 1:
            text = EMAIL.sub(_count(counter, "email"), text)
            text = URL.sub(_count(counter, "link"), text)
            if profile == RedactProfile.BR:
                text = CPF.sub(_count(counter, "CPF"), text)
                text = RG.sub(_count(counter, "RG"), text)
            text = PHONE_CANDIDATE.sub(phone, text)
            text = PERSONAL.sub(_count(counter, "personal detail"), text)
            if cv.name:
                text = re.sub(re.escape(cv.name.strip()), _count(counter, "name"), text, flags=re.IGNORECASE)
            for part in name_parts:
                text = re.sub(rf"(?<!\w){re.escape(part)}(?!\w)", _count(counter, "name"), text,
                              flags=re.IGNORECASE)
        return text

    update: dict = {}
    if level >= 1:
        for field in ("name", "email", "phone"):
            if getattr(cv, field):
                update[field] = None
                removed.append(field)
        if cv.links:
            update["links"] = []
            removed.append(f"links ({len(cv.links)})")
    if level >= 2 and cv.location:
        update["location"] = None
        removed.append("location")
    if level >= 3:
        dated = [school for school in cv.education if school.start or school.end]
        if dated:
            removed.append(f"education dates ({len(dated)} entries)")
        education = [school.model_copy(update={"start": None, "end": None}) for school in cv.education]
    else:
        education = cv.education

    update["headline"] = scrub(cv.headline)
    update["summary"] = scrub(cv.summary)
    update["experience"] = [
        job.model_copy(update={"description": scrub(job.description),
                               "highlights": [scrub(item) for item in job.highlights]})
        for job in cv.experience]
    update["education"] = education

    if counter:
        removed.append("in free text: " + ", ".join(f"{label} ×{count}" for label, count in sorted(counter.items())))
    return cv.model_copy(update=update), removed
