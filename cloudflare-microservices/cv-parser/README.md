# CV Parser

Service #20 in [`../SERVICES.md`](../SERVICES.md). It turns a CV into structured JSON
for job boards, applicant tracking systems and recruitment tools.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/cvs` | `cvs:parse` | `cv` |
| GET | `/api/health` | public | status, plus `checks.db` |

Form fields:

- **either** `file`: DOCX, PDF, image, or `.txt` / `.md`; **or** `text`, the CV's text.
- `redact` (default `NONE`): pseudonymise for blind screening and data minimisation. Each profile includes
  the one before it:
  - `MINIMAL`: name, email, phone and links are removed. In free text, emails, links, phone numbers, the name
    and personal details (date of birth, age, marital status, nationality) are replaced.
  - `NAME_BLIND` (UK name-blind hiring): also the location.
  - `AGE_BLIND`: also education dates, which reveal age.
  - `DE`: the same as `AGE_BLIND`.
  - `BR`: `AGE_BLIND` plus CPF and RG numbers.
- `mask_sensitive` (default `false`): replaces sentences about health, religion, union membership or sexual
  orientation with `[sensitive: <category>]`. This is keyword-based and best effort.
- `experience_totals` (default `false`): adds months of experience worked out from the stated dates.
- `document_checks` (default `false`): adds facts about the document (see step 6 below).

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "file=@ada.docx" http://127.0.0.1:8001/api/cvs
```

```json
{
  "_data": {
    "cv": {
      "id": "6c1e…",
      "fields": {
        "is_cv": true, "document_language": "en",
        "name": "Ada Lovelace", "headline": "Senior Data Engineer",
        "email": "ada@example.com", "phone": "+44 7700 900123", "location": "London, UK",
        "links": [{ "label": "LinkedIn", "url": "linkedin.com/in/ada" }],
        "summary": "…",
        "experience": [
          { "title": "Senior Data Engineer", "employer": "Analytical Engines Ltd", "location": null,
            "start": "2021-03", "end": null, "current": true, "description": "…", "highlights": ["Cut costs 30%"] },
          { "title": "Data Engineer", "employer": "Difference Co", "location": null,
            "start": "2017", "end": "2021", "current": false, "description": null, "highlights": [] }
        ],
        "education": [{ "institution": "University of London", "qualification": "BSc",
                        "field_of_study": "Mathematics", "start": "2013", "end": "2016", "grade": null }],
        "skills": [{ "name": "Python", "evidence": "Skills: Python, SQL" }, { "name": "SQL", "evidence": null }],
        "languages": [{ "language": "Portuguese", "level": "B2", "cefr": "B2" }],
        "certifications": []
      },
      "current_positions": ["Senior Data Engineer at Analytical Engines Ltd"],
      "validated": true,
      "processing_warnings": [],
      "experience_totals": null,
      "document_checks": null,
      "redaction": { "profile": "NONE", "mask_sensitive": false, "removed": [] },
      "text_source": "DOCX",
      "text_chars": 2140,
      "provider": "groq", "model": "llama-3.3-70b-versatile",
      "created_date": "2026-12-04T15:10:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

## How it works

1. **Text.** The text comes from one of four places:
   - **DOCX:** read here with the Python standard library (`documents.py`), with no OCR call. Headers are
     included, because many CV templates put the name and contact details there. Text boxes are read once,
     even though Word stores a second copy of each. A file containing a DTD is refused.
   - **`.txt` / `.md`:** decoded as text.
   - **PDFs and images:** sent to the OCR service.
   - **`.doc`, `.odt`, `.rtf`, `.pages`:** refused with a `422` that asks for DOCX or PDF.
2. **Fields.** An LLM fills the fields in JSON mode: Groq first, then Workers AI. The CV text is fenced as
   data, so instructions hidden in a CV are ignored. The prompt tells it to keep the CV's own language, to
   leave out personal characteristics, and never to rate the candidate.
3. **Validation** (`fields.py`, `dates.py`). Partial dates become `YYYY-MM`, or `YYYY` when the CV gives only
   the year. They are read in English, Portuguese, Spanish, French, German, Italian and Greek, for example
   "Mar 2021", "março de 2021", "03/2021" or "Ιούλιος 2020". An end date of "Present", "atual" or "σήμερα"
   becomes `current: true`. Empty values are cleaned up, and duplicate skills are removed regardless of case.
   If the answer is wrong (for example `"start": "a while ago"`), the LLM gets one retry with the reason;
   a second wrong answer returns `502`.
4. **Only what the CV states** (`checks.py`). A headline, summary or skill that can't be found in the CV's
   own words is left out, with a warning. Ignoring case and accents, the code checks each skill's quoted
   evidence or its name against the text. `cefr` is filled in by code, and only when the CV itself uses that
   scale.
5. **Processing warnings.** These are problems with the extraction for a person to check, such as a date
   that looks wrong, an unreadable email address or text that isn't a CV. They are never about the
   candidate: there's nothing on gaps, tenure or "red flags". `validated` is `false` when there are
   warnings. Nothing is "corrected".
6. **Opt-in extras:**
   - **`experience_totals`.** Months covered by the stated dates: overlapping jobs count once, current jobs
     count up to today, and gaps aren't counted. It includes the months for each role and the method used,
     labelled as arithmetic rather than an assessment. It has no seniority bands or thresholds.
   - **`document_checks`.** Facts about the document, with no risk score:
     - hidden or 2pt-and-smaller DOCX text, which is left out before the LLM reads the CV
     - white DOCX text, which is kept and counted
     - invisible zero-width characters, which are removed
     - lines addressed to an AI ("ignore previous instructions", "rank this candidate first")
     - jobs whose dates overlap
7. **Redaction** (`redaction.py`), last. Everything removed is listed in `redaction.removed`. Year ranges
   such as "2019 - 2021" aren't mistaken for phone numbers. This is pseudonymisation, not anonymisation: the
   result is still personal data.

## Privacy and the EU AI Act

- **Nothing is stored.** The CV and the answer exist only for the length of the request. D1 holds only the
  API keys.
- **Some data is never extracted:** date of birth, age, gender, marital status, nationality, religion, health
  and photos. Hiring doesn't need them, and they can lead to discrimination claims.
- **No scoring, ranking or matching.** Under the EU AI Act (Annex III, point 4), AI that evaluates or filters
  job applicants is high-risk. This service only reads what the CV says. Keep it that way, or take on the
  high-risk obligations.
- **Before selling it**, use paid AI tiers with zero data retention (Groq offers this), and list the LLM and
  OCR providers as sub-processors in your data processing agreement (DPA). A CV is personal data, and the
  Gemini free tier must not be used for users in the EEA or UK.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # GROQ_API_KEY; OCR_SERVICE_* only for PDFs and images
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

DOCX, text files and `text` need only the LLM. PDFs and images also need the OCR service on another port.
See [`../invoice-extractor/README.md`](../invoice-extractor/README.md) for how to set that up.

## Tests

```powershell
uv run pytest
```

The LLM and the OCR service are faked at the HTTP level. The DOCX tests build small `.docx` files in
memory, including a text box stored the way Word stores it, and hidden, tiny and white text.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create cv-parser-db                              # paste the database_id into wrangler.jsonc
npx wrangler d1 execute cv-parser-db --remote --file=./migrations/001_create_api_keys.sql
npx wrangler secret put GROQ_API_KEY
npx wrangler secret put OCR_SERVICE_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute cv-parser-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy
```
