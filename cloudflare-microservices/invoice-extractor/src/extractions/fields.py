"""
The fields each document type is extracted into. The LLM's JSON is validated
against these models, so a wrong type ("total": "about 230") is caught and the
model is asked again. Lenient where models vary (date formats, currency case),
strict on meaning.
"""
import re
from datetime import date
from typing import Annotated, Optional

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, create_model


def _blank_to_none(value):
    return None if isinstance(value, str) and not value.strip() else value


def _currency(value):
    value = _blank_to_none(value)
    if value is None:
        return None
    code = str(value).strip().upper()
    symbols = {"$": None, "€": "EUR", "£": "GBP", "¥": "JPY", "R$": "BRL"}  # "$" alone is ambiguous
    if code in symbols:
        return symbols[code]
    return code if re.fullmatch(r"[A-Z]{3}", code) else None


def _amount(value):
    """'1,234.50', '$230', '230.00 NZD' -> 230.0. Not a number -> left for validation to reject."""
    value = _blank_to_none(value)
    if isinstance(value, str):
        cleaned = re.sub(r"[^\d.,\-]", "", value)
        if re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+,\d{1,2}", cleaned):  # 1.234,50 (European)
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
        return cleaned or value
    return value


Text = Annotated[Optional[str], BeforeValidator(_blank_to_none)]
Amount = Annotated[Optional[float], BeforeValidator(_amount)]
Currency = Annotated[Optional[str], BeforeValidator(_currency)]
Day = Annotated[Optional[date], BeforeValidator(_blank_to_none)]


class Fields(BaseModel):
    model_config = ConfigDict(extra="ignore")


class LineItem(Fields):
    description: Text = None
    quantity: Amount = None
    unit_price: Amount = None
    amount: Amount = None


class InvoiceFields(Fields):
    vendor_name: Text = None
    vendor_address: Text = None
    vendor_tax_id: Text = Field(None, description="VAT / GST / ABN / EIN number")
    customer_name: Text = None
    invoice_number: Text = None
    invoice_date: Day = None
    due_date: Day = None
    currency: Currency = Field(None, description="ISO 4217 code, e.g. NZD")
    subtotal: Amount = None
    tax: Amount = None
    total: Amount = None
    line_items: list[LineItem] = Field(default_factory=list)


class ReceiptFields(Fields):
    merchant_name: Text = None
    merchant_address: Text = None
    date: Day = None
    time: Text = None
    currency: Currency = None
    subtotal: Amount = None
    tax: Amount = None
    tip: Amount = None
    total: Amount = None
    payment_method: Text = Field(None, description="cash, card, ...")
    line_items: list[LineItem] = Field(default_factory=list)


class BusinessCardFields(Fields):
    name: Text = None
    job_title: Text = None
    company: Text = None
    emails: list[str] = Field(default_factory=list)
    phones: list[str] = Field(default_factory=list)
    website: Text = None
    address: Text = None


# For CUSTOM extraction: the field types a caller may ask for.
CUSTOM_TYPES = {
    "string": Text,
    "number": Amount,
    "integer": Optional[int],
    "boolean": Optional[bool],
    "date": Day,
    "string[]": list[str],
    "number[]": list[float],
}
CUSTOM_FIELD_NAME = re.compile(r"^[a-z][a-z0-9_]{0,49}$")
MAX_CUSTOM_FIELDS = 30


def custom_fields_model(spec: dict[str, str]) -> type[Fields]:
    """A pydantic model from {"field_name": "string" | "number" | ...}. Raises ValueError on a bad spec."""
    if not spec or len(spec) > MAX_CUSTOM_FIELDS:
        raise ValueError(f"custom fields must name 1 to {MAX_CUSTOM_FIELDS} fields")
    definitions = {}
    for name, kind in spec.items():
        if not CUSTOM_FIELD_NAME.match(name):
            raise ValueError(f"field name {name!r} must be snake_case, up to 50 characters")
        if kind not in CUSTOM_TYPES:
            raise ValueError(f"field {name!r} has unknown type {kind!r}; use one of {sorted(CUSTOM_TYPES)}")
        field_type = CUSTOM_TYPES[kind]
        default = Field(default_factory=list) if kind.endswith("[]") else None
        definitions[name] = (field_type, default)
    return create_model("CustomFields", __base__=Fields, **definitions)


def describe(model: type[BaseModel]) -> str:
    """A compact JSON-like description of a model's fields for the prompt."""
    schema = model.model_json_schema()
    definitions = schema.get("$defs", {})

    def kind(prop: dict) -> str:
        if "$ref" in prop:
            return describe_object(definitions[prop["$ref"].split("/")[-1]])
        options = prop.get("anyOf", [prop])
        types = [option for option in options if option.get("type") != "null"]
        option = types[0] if types else {}
        if "$ref" in option:
            return describe_object(definitions[option["$ref"].split("/")[-1]])
        if option.get("type") == "array":
            return f"[{kind(option.get('items', {}))}]"
        if option.get("format") == "date":
            return "YYYY-MM-DD"
        return option.get("type", "string")

    def describe_object(obj: dict) -> str:
        parts = []
        for name, prop in obj.get("properties", {}).items():
            note = f" ({prop['description']})" if prop.get("description") else ""
            parts.append(f'"{name}": {kind(prop)}{note}')
        return "{" + ", ".join(parts) + "}"

    return describe_object(schema)
