# CV Parser

Service #20 in [`../SERVICES.md`](../SERVICES.md). It turns a CV into structured JSON
for job boards, applicant tracking systems and recruitment tools.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/cvs` | `cvs:parse` | `cv` |
| GET | `/api/health` | public | status, plus `checks.db` |

Form fields:

- **either** `file`: DOCX, PDF, image, or `.txt` / `.md`; **or** `text`, the CV's text.
- `anonymise` (default `false`): remove the candidate's identity, for blind screening.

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
        "skills": ["Python", "SQL"],
        "languages": [{ "language": "Portuguese", "level": "B2" }],
        "certifications": []
      },
      "experience": { "total_months": 120, "total_years": 10.0,
                      "current_role": "Senior Data Engineer at Analytical Engines Ltd" },
      "validated": true,
      "issues": [],
      "anonymised": false,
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
4. **Checks** (`checks.py`). Total experience is calculated in Python: overlapping jobs count once, and
   current jobs count up to today. Problems are listed in `issues` and `validated` becomes `false`, but
   nothing is "corrected". Examples:
   - a job that ends before it starts
   - a start date in the future
   - an email address that doesn't look valid
   - a document that isn't a CV
5. **`anonymise=true`.** Name, email, phone, location and links are emptied. In the headline, summary and job
   descriptions, emails, links, phone numbers and the name are replaced with `[email]`, `[link]`, `[phone]`
   and `[name]`. Year ranges such as "2019 - 2021" are not mistaken for phone numbers. This is best effort: a
   CV can still identify someone in other ways.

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
memory, including a text box stored the way Word stores it.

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
