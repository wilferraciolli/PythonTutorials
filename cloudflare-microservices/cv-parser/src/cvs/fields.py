"""
The structure a CV is extracted into. The LLM's JSON is validated against
these models, so an unusable value ("start": "a while ago") is caught and the
model is asked again. Lenient on format (date styles, blank strings, null
lists), strict on meaning.

Deliberately absent: date of birth, age, gender, marital status, nationality,
photo. They aren't needed to read a CV and invite discrimination claims.
"""
from typing import Annotated, Optional

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from cvs.dates import is_present, partial_date

MAX_LIST_ITEMS = 100


def _blank_to_none(value):
    return None if isinstance(value, str) and not value.strip() else value


def _strings(value):
    """None -> [], strips blanks and case-insensitive duplicates."""
    if value is None:
        return []
    if not isinstance(value, list):
        return value  # left for validation to reject
    seen, result = set(), []
    for item in value:
        if not isinstance(item, str):
            item = str(item) if isinstance(item, (int, float)) else item
        if isinstance(item, str):
            item = item.strip()
            if not item or item.lower() in seen:
                continue
            seen.add(item.lower())
        result.append(item)
    return result[:MAX_LIST_ITEMS]


def _items(value):
    return [] if value is None else value


def _flag(default: bool):
    return lambda value: default if value is None else value


Text = Annotated[Optional[str], BeforeValidator(_blank_to_none)]
PartialDate = Annotated[Optional[str], BeforeValidator(partial_date), Field(description="YYYY-MM or YYYY")]
Strings = Annotated[list[str], BeforeValidator(_strings)]


class Fields(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Link(Fields):
    label: Text = Field(None, description="LinkedIn, GitHub, portfolio, ...")
    url: Text = None


class Job(Fields):
    title: Text = None
    employer: Text = None
    location: Text = None
    start: PartialDate = None
    end: PartialDate = None
    current: Annotated[bool, BeforeValidator(_flag(False))] = Field(False, description="true while ongoing")
    description: Text = None
    highlights: Strings = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _present_end(cls, data):
        # "end": "Present" / "atual" / "σήμερα" means an ongoing role.
        if isinstance(data, dict) and is_present(data.get("end")):
            return {**data, "end": None, "current": True}
        return data


class Education(Fields):
    institution: Text = None
    qualification: Text = Field(None, description="degree, diploma or certificate, as written")
    field_of_study: Text = None
    start: PartialDate = None
    end: PartialDate = None
    grade: Text = None

    @model_validator(mode="before")
    @classmethod
    def _present_end(cls, data):
        if isinstance(data, dict) and is_present(data.get("end")):
            return {**data, "end": None}
        return data


class Language(Fields):
    language: Text = None
    level: Text = Field(None, description="as written, e.g. native, fluent, C1")


class Certification(Fields):
    name: Text = None
    issuer: Text = None
    date: PartialDate = None


class CvFields(Fields):
    is_cv: Annotated[bool, BeforeValidator(_flag(True))] = Field(
        True, description="false when the text is not a CV or résumé")
    document_language: Text = Field(None, description="ISO 639-1 code of the CV's language, e.g. en, pt, el")
    name: Text = None
    headline: Text = Field(None, description="the professional title under the name")
    email: Text = None
    phone: Text = None
    location: Text = Field(None, description="city and country, as written")
    links: Annotated[list[Link], BeforeValidator(_items)] = Field(default_factory=list)
    summary: Text = None
    experience: Annotated[list[Job], BeforeValidator(_items)] = Field(
        default_factory=list, description="most recent first")
    education: Annotated[list[Education], BeforeValidator(_items)] = Field(
        default_factory=list, description="most recent first")
    skills: Strings = Field(default_factory=list)
    languages: Annotated[list[Language], BeforeValidator(_items)] = Field(default_factory=list)
    certifications: Annotated[list[Certification], BeforeValidator(_items)] = Field(default_factory=list)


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
        return option.get("type", "string")

    def describe_object(obj: dict) -> str:
        parts = []
        for name, prop in obj.get("properties", {}).items():
            note = f" ({prop['description']})" if prop.get("description") else ""
            parts.append(f'"{name}": {kind(prop)}{note}')
        return "{" + ", ".join(parts) + "}"

    return describe_object(schema)
