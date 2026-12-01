from datetime import date, datetime
from typing import Annotated, Optional
from urllib.parse import urlsplit

from pydantic import AfterValidator, BaseModel, Field
from wiltech_labs_rest import ApiResponse, BlankAsNone, FieldMetadata, LinkedResource, NoMetadata, UtcTimestamp

from links.constants import CUSTOM_CODE_PATTERN, MAX_TITLE_LENGTH, MAX_URL_LENGTH


def _check_web_url(value: str) -> str:
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("must be an absolute http:// or https:// URL")
    return value


# Kept as the exact string the client sent (pydantic's HttpUrl would rewrite it,
# e.g. add a trailing slash), checked to be an absolute web address.
WebUrl = Annotated[str, Field(min_length=1, max_length=MAX_URL_LENGTH), AfterValidator(_check_web_url)]

OptionalTitle = Annotated[Optional[Annotated[str, Field(max_length=MAX_TITLE_LENGTH)]], BlankAsNone]
OptionalCode = Annotated[Optional[Annotated[str, Field(pattern=CUSTOM_CODE_PATTERN)]], BlankAsNone]


# --- Request ------------------------------------------------------------------

class LinkCreateRequest(BaseModel):
    """Body of `POST /links`. Also the `_data` of `GET /links/template`."""
    url: WebUrl
    code: OptionalCode = Field(None, description="Custom short code; generated when left out")
    title: OptionalTitle = None
    expires_date: Optional[datetime] = Field(None, description="After this, the short link answers 410 Gone")


class LinkUpdateRequest(BaseModel):
    """Body of `PUT /links/{id}`: replaces the destination, title and expiry. The code never changes."""
    url: WebUrl
    title: OptionalTitle = None
    expires_date: Optional[datetime] = None


# --- DTO ----------------------------------------------------------------------

class LinkDTO(LinkedResource):
    id: str
    code: str
    short_url: str
    url: str
    title: Optional[str] = None
    click_count: int
    expires_date: Optional[UtcTimestamp] = None
    last_clicked_date: Optional[UtcTimestamp] = None
    created_date: UtcTimestamp


class DailyClicksDTO(BaseModel):
    date: date
    clicks: int


class ClickCountDTO(BaseModel):
    value: str
    clicks: int


class LinkStatsDTO(LinkedResource):
    link_id: str
    code: str
    days: int
    total_clicks: int = Field(description="All time")
    period_clicks: int = Field(description="In the last `days` days")
    daily: list[DailyClicksDTO]
    countries: list[ClickCountDTO]
    referrers: list[ClickCountDTO]
    devices: list[ClickCountDTO]


# --- Metadata -----------------------------------------------------------------

class LinkMetadata(BaseModel):
    id: FieldMetadata
    code: FieldMetadata
    short_url: FieldMetadata
    url: FieldMetadata
    title: FieldMetadata
    click_count: FieldMetadata
    last_clicked_date: FieldMetadata
    created_date: FieldMetadata


class LinkTemplateMetadata(BaseModel):
    url: FieldMetadata
    code: FieldMetadata
    title: FieldMetadata


# --- Response -----------------------------------------------------------------

LinkResponse = ApiResponse[LinkDTO, LinkMetadata]
LinkListResponse = ApiResponse[list[LinkDTO], LinkMetadata]
LinkTemplateResponse = ApiResponse[LinkCreateRequest, LinkTemplateMetadata]
LinkStatsResponse = ApiResponse[LinkStatsDTO, NoMetadata]  # read-only numbers: no field rules
