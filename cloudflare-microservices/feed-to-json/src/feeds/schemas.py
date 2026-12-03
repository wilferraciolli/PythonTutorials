from typing import Optional

from pydantic import BaseModel, Field
from wiltech_labs_rest import ApiResponse, NoMetadata, UtcTimestamp


class ItemDTO(BaseModel):
    id: str
    title: str
    url: Optional[str] = None
    summary: str = Field(description="Plain text, at most ~500 characters")
    author: Optional[str] = None
    published: Optional[UtcTimestamp] = None
    image: Optional[str] = None
    tags: list[str]
    feed_title: Optional[str] = Field(None, description="Set in merged results")


class FeedDTO(BaseModel):
    url: str = Field(description="What you asked for")
    feed_url: str = Field(description="Where the feed actually is (after redirects and discovery)")
    title: str
    site_url: Optional[str] = None
    description: Optional[str] = None
    format: str = Field(description="rss20, atom10, json, ...")
    items: list[ItemDTO]
    fetched_date: UtcTimestamp
    cached: bool


class MergeRequest(BaseModel):
    urls: list[str] = Field(min_length=1, max_length=10)
    limit: int = Field(50, ge=1, le=200)
    q: Optional[str] = Field(None, max_length=100, description="Only items whose title, summary or tags contain it")


class SourceDTO(BaseModel):
    url: str
    title: Optional[str] = None
    items: int
    error: Optional[str] = None


class MergedDTO(BaseModel):
    sources: list[SourceDTO]
    items: list[ItemDTO]


FeedResponse = ApiResponse[FeedDTO, NoMetadata]
MergedResponse = ApiResponse[MergedDTO, NoMetadata]
