from typing import Optional

from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from conversions.enums import Converter


class ConversionCacheModel(BaseModel):
    """A `conversion_cache` row."""
    cache_key: str
    converter: Converter
    markdown: str
    tokens: Optional[int] = None
    created_date: UtcDateTime
