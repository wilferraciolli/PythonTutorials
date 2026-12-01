from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from ocr.enums import OcrProvider


class OcrCacheModel(BaseModel):
    """An `ocr_cache` row. `pages` is JSON."""
    cache_key: str
    result_id: str
    provider: OcrProvider
    model: str
    pages: str
    created_date: UtcDateTime
