from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp


class ReadFormat(str, Enum):
    MARKDOWN = "MARKDOWN"  # the main content
    METADATA = "METADATA"  # title, description, Open Graph, canonical...
    LINKS = "LINKS"        # every link, absolute, internal or external
    JSON = "JSON"          # fields you name, filled by an LLM from the content


class ReadRequest(BaseModel):
    url: str = Field(max_length=2048)
    format: ReadFormat = ReadFormat.MARKDOWN
    render_js: bool = Field(False, description="Load the page in a real browser first (Browser Rendering)")
    fields: Optional[dict[str, str]] = Field(
        None, description='format=JSON: {"field_name": "what it is"}, e.g. {"price": "the product price as a number"}')

    @field_validator("fields")
    @classmethod
    def fields_shape(cls, value):
        if value is not None and not 1 <= len(value) <= 30:
            raise ValueError("name 1 to 30 fields")
        return value


class LinkDTO(BaseModel):
    url: str
    text: str
    internal: bool


class MetadataDTO(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    canonical_url: Optional[str] = None
    language: Optional[str] = None
    site_name: Optional[str] = None
    image: Optional[str] = None
    author: Optional[str] = None
    published: Optional[str] = None
    type: Optional[str] = None
    favicon: Optional[str] = None
    open_graph: dict[str, str]


class PageDTO(BaseModel):
    url: str
    final_url: str
    format: ReadFormat
    rendered: bool
    title: Optional[str] = None
    markdown: Optional[str] = None
    metadata: Optional[MetadataDTO] = None
    links: Optional[list[LinkDTO]] = None
    data: Optional[dict[str, Any]] = None
    provider: Optional[str] = Field(None, description="format=JSON: who filled the fields")
    fetched_date: UtcTimestamp
    cached: bool


PageResponse = ApiResponse[PageDTO, NoMetadata]
