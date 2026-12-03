import json

import pytest
from fastapi.testclient import TestClient

from extractions.checks import money_issues
from extractions.fields import InvoiceFields, ReceiptFields, custom_fields_model, describe
from main import app

INVOICE_TEXT = "ACME Ltd  GST 123-456-789\nInvoice #1042  20/11/2026\nWidget 2 x 100.00 = 200.00\nGST 30.00\nTotal NZD 230.00"
GOOD_INVOICE = {
    "vendor_name": "ACME Ltd", "vendor_tax_id": "123-456-789", "invoice_number": "1042",
    "invoice_date": "2026-11-20", "currency": "nzd", "subtotal": "200.00", "tax": 30, "total": "$230.00",
    "line_items": [{"description": "Widget", "quantity": 2, "unit_price": 100, "amount": 200}],
    "made_up_key": "ignored",
}


def extract(client, key, expected=200, files=None, **form):
    response = client.post("/api/extractions", data=form, files=files, headers=key)
    assert response.status_code == expected, response.text
    return response.json()


def test_needs_an_api_key(client):
    assert client.post("/api/extractions", data={"text": "x"}).status_code == 401


def test_invoice_from_text(client, key, llm):
    llm.answer(GOOD_INVOICE)
    body = extract(client, key, text=INVOICE_TEXT)
    result = body["_data"]["extraction"]
    fields = result["fields"]
    assert fields["currency"] == "NZD" and fields["total"] == 230.0 and fields["invoice_date"] == "2026-11-20"
    assert fields["customer_name"] is None and "made_up_key" not in fields
    assert result["validated"] is True and result["issues"] == []
    assert result["text_source"] == "TEXT" and result["kind"] == "INVOICE"
    assert body["_messages"] == []

    prompt = json.loads(llm.requests[0].content)["messages"]
    assert '"invoice_date": YYYY-MM-DD' in prompt[0]["content"]
    assert prompt[1]["content"].startswith("<text>\nACME Ltd")


def test_file_goes_through_the_ocr_service(client, key, llm, ocr):
    ocr.text(INVOICE_TEXT, provider="GROQ")
    llm.answer(GOOD_INVOICE)
    result = extract(client, key, files={"file": ("inv.png", b"\x89PNG", "image/png")})["_data"]["extraction"]
    assert result["text_source"] == "OCR:GROQ"
    request = ocr.requests[0]
    assert str(request.url) == "https://ocr.example.com/api/ocr"
    assert request.headers["x-api-key"] == "wtk_ocr"


@pytest.mark.parametrize("status,expected", [(422, 422), (429, 429), (502, 502), (503, 502)])
def test_ocr_errors_are_passed_on_sensibly(client, key, ocr, status, expected):
    ocr.add(status, {"detail": "PDFs need GEMINI or OCRSPACE"}, {"retry-after": "20"})
    body = extract(client, key, expected=expected, files={"file": ("a.pdf", b"%PDF", "application/pdf")})
    if status == 422:
        assert body["detail"] == "OCR: PDFs need GEMINI or OCRSPACE"


def test_sums_that_dont_add_up_are_reported(client, key, llm):
    wrong = dict(GOOD_INVOICE, total=250, line_items=[{"description": "Widget", "quantity": 2,
                                                       "unit_price": 100, "amount": 180}])
    llm.answer(wrong)
    body = extract(client, key, text=INVOICE_TEXT)
    result = body["_data"]["extraction"]
    assert result["validated"] is False
    assert result["issues"] == [
        "Line 1: 2.0 x 100.0 is not 180.0.",
        "Line items add up to 180.0, but the subtotal is 200.0.",
        "Subtotal 200.0 + tax 30.0 is 230.0, but the total is 250.0.",
    ]
    assert body["_messages"][0]["type"] == "WARNING"


def test_bad_answer_is_retried_then_502(client, key, llm):
    llm.answer({"invoice_date": "sometime last week"}).answer(GOOD_INVOICE)
    assert extract(client, key, text=INVOICE_TEXT)["_data"]["extraction"]["fields"]["total"] == 230.0
    assert "could not be used" in json.loads(llm.requests[1].content)["messages"][-1]["content"]

    llm.answer("nope").answer({"total": "lots"})
    extract(client, key, expected=502, text=INVOICE_TEXT)


def test_custom_fields(client, key, llm):
    llm.answer({"policy_number": "P-77", "renewal": "2027-03-01", "premium": "1,234.50", "insured": ["Ada"]})
    spec = json.dumps({"policy_number": "string", "renewal": "date", "premium": "number", "insured": "string[]"})
    fields = extract(client, key, kind="CUSTOM", custom_fields=spec, text="policy ...")["_data"]["extraction"]["fields"]
    assert fields == {"policy_number": "P-77", "renewal": "2027-03-01", "premium": 1234.5, "insured": ["Ada"]}


@pytest.mark.parametrize("form", [
    {"kind": "CUSTOM", "text": "x"},                                            # no custom_fields
    {"kind": "CUSTOM", "text": "x", "custom_fields": "not json"},
    {"kind": "CUSTOM", "text": "x", "custom_fields": '{"Bad Name": "string"}'},
    {"kind": "CUSTOM", "text": "x", "custom_fields": '{"a": "uuid"}'},
    {"kind": "INVOICE", "text": "x", "custom_fields": '{"a": "string"}'},      # only for CUSTOM
    {"kind": "PASSPORT", "text": "x"},
    {},                                                                        # neither file nor text
    {"text": "   "},
])
def test_bad_requests(client, key, form):
    extract(client, key, expected=422, **form)


def test_file_and_text_together(client, key):
    extract(client, key, expected=422, text="x", files={"file": ("a.png", b"x", "image/png")})


def test_no_ocr_configured_is_503(database_path, key):
    # The real dependency: no OCR_SERVICE_URL set.
    response = TestClient(app).post("/api/extractions", files={"file": ("a.png", b"x", "image/png")}, headers=key)
    assert response.status_code == 503
    assert "OCR_SERVICE_URL" in response.json()["detail"]


def test_kinds(client):
    kinds = {k["kind"]: k["fields"] for k in client.get("/api/extractions/kinds").json()["_data"]["kinds"]}
    assert set(kinds) == {"INVOICE", "RECEIPT", "BUSINESS_CARD", "CUSTOM"}
    assert '"line_items": [{"description": string' in kinds["INVOICE"]


# --- Units ----------------------------------------------------------------------

@pytest.mark.parametrize("raw,amount", [("1,234.50", 1234.5), ("1.234,50", 1234.5), ("NZD 230", 230.0),
                                        ("-5.00", -5.0), (12, 12.0)])
def test_amount_parsing(raw, amount):
    assert InvoiceFields(total=raw).total == amount


@pytest.mark.parametrize("raw,code", [("nzd", "NZD"), ("€", "EUR"), ("$", None), ("dollars", None)])
def test_currency(raw, code):
    assert InvoiceFields(currency=raw).currency == code


def test_tax_inclusive_receipt_is_fine():
    receipt = ReceiptFields(subtotal=23.0, tax=3.0, total=23.0)  # GST-inclusive prices
    assert money_issues(receipt) == []


def test_describe_custom_model():
    model = custom_fields_model({"amount_due": "number", "tags": "string[]"})
    assert describe(model) == '{"amount_due": number, "tags": [string]}'
