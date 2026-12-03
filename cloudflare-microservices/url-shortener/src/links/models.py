from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from links.enums import Device


class LinkModel(BaseModel):
    """A `links` database row."""
    id: str
    code: str
    url: str
    title: Optional[str] = None
    owner_key_id: str
    click_count: int
    expires_date: Optional[UtcDateTime] = None
    last_clicked_date: Optional[UtcDateTime] = None
    created_date: UtcDateTime


class ClickModel(BaseModel):
    """A `clicks` database row (written on every redirect)."""
    id: str
    link_id: str
    clicked_date: UtcDateTime
    country: Optional[str] = None
    referrer_host: Optional[str] = None
    device: Device


class CountModel(BaseModel):
    """One row of a `GROUP BY ... COUNT(*)` over clicks."""
    value: str
    clicks: int
