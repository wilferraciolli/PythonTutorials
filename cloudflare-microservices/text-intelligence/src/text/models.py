from pydantic import BaseModel
from wiltech_labs_rest import UtcDateTime

from text.enums import Operation


class AnalysisCacheModel(BaseModel):
    """An `analysis_cache` row: a result DTO stored as JSON."""
    cache_key: str
    operation: Operation
    result: str
    created_date: UtcDateTime
