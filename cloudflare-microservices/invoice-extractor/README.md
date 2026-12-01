# Invoice Extractor

Service #3 in [`../SERVICES.md`](../SERVICES.md) and step 6 of its build order.
It introduces service-to-service calls and structured output.

It turns a document into **fields**, not just text: invoices, receipts,
business cards, or any fields you name.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/extractions` | `extractions:create` | `extraction` |
| GET | `/api/extractions/kinds` | public | each kind and the fields it returns |
| GET | `/api/health` | public | status, plus `checks.db` |

Form fields:

- `kind`: `INVOICE` (default), `RECEIPT`, `BUSINESS_CARD` or `CUSTOM`.
- **either** `file`, a PDF or image read by the OCR service, **or** `text`,
  the document's text if you already have it.
- `custom_fields`: only with `kind=CUSTOM`. A JSON object of
  `"snake_case_name": type`, where type is `string`, `number`, `integer`,
  `boolean`, `date`, `string[]` or `number[]`.

```powershell
curl.exe -H "X-Api-Key: wtk_..." -F "kind=INVOICE" -F "file=@invoice.pdf" http://127.0.0.1:8001/api/extractions
```

```json
{
  "_data": {
    "extraction": {
      "id": "0b8f…",
      "kind": "INVOICE",
      "fields": {
        "vendor_name": "ACME Ltd", "vendor_tax_id": "123-456-789", "customer_name": null,
        "invoice_number": "1042", "invoice_date": "2026-11-20", "due_date": null, "currency": "NZD",
        "subtotal": 200.0, "tax": 30.0, "total": 230.0,
        "line_items": [{ "description": "Widget", "quantity": 2.0, "unit_price": 100.0, "amount": 200.0 }]
      },
      "validated": true,
      "issues": [],
      "text_source": "OCR:GEMINI",
      "text_chars": 412,
      "provider": "groq", "model": "llama-3.3-70b-versatile",
      "created_date": "2026-12-01T23:05:00Z"
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

## How it works

1. **Text:** a `file` goes to the OCR service (`POST {OCR_SERVICE_URL}/api/ocr`
   with its own API key). OCR errors are passed on sensibly: `422` stays `422`
   ("PDFs need GEMINI or OCRSPACE"), `429` stays `429` with `Retry-After`, and
   anything else is a `502`.
2. **Fields:** an LLM (Groq first, then Workers AI if Groq fails) gets the text
   fenced as data, plus the list of fields with their types, and replies in
   JSON mode.
3. **Validation:** the reply is parsed into a pydantic model (`fields.py`).
   This step is lenient where documents vary: `"$1,234.50"`, `"1.234,50"` and
   `"NZD 230"` all become numbers, and `"nzd"` or `"€"` become ISO currency
   codes. It is strict on meaning: `"sometime last week"` is not a date. A
   wrong answer gets one retry with the reason, and a second wrong answer is a
   `502`.
4. **Arithmetic checks** (`checks.py`) compare quantity × unit price with each
   line amount, the lines with the subtotal, and subtotal + tax (+ tip) with the
   total. Tax-inclusive receipts are allowed. Nothing is "corrected": each
   problem is listed in `issues`, `validated` becomes `false`, and `_messages`
   gets a `WARNING`, so a person or the calling app can review it.

Results aren't cached here. The OCR service already caches the expensive part
(reading the file), and the LLM call is cheap.

## Run locally

Run the OCR service on another port, create a key there, and point this
service at it:

```powershell
# terminal 1, in ../ocr-service
uv run python scripts/create_api_key.py "invoice-extractor"     # copy the key
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8002

# terminal 2, here
uv sync
Copy-Item .env.example .env       # GROQ_API_KEY, and OCR_SERVICE_API_KEY = the key from terminal 1
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

Callers that already have the text (e.g. from Doc → Markdown) can send `text`
and don't need the OCR service at all.

## Tests

```powershell
uv run pytest
```

Both the LLM and the OCR service are faked at the HTTP level.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create invoice-extractor-db                    # paste the database_id into wrangler.jsonc
npx wrangler d1 execute invoice-extractor-db --remote --file=./migrations/001_create_api_keys.sql
npx wrangler secret put GROQ_API_KEY
npx wrangler secret put OCR_SERVICE_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute invoice-extractor-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

Set `OCR_SERVICE_URL` in `wrangler.jsonc` to the deployed OCR Worker. A
Cloudflare **Service Binding** between the two Workers would avoid the public
hop. That is a later improvement, and `OcrClient` is the only class it would
change.
