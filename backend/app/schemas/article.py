from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ArticleOut(BaseModel):
    id: UUID
    title: str
    description: str | None
    content: str | None
    url: str
    source: str
    author: str | None
    published_at: datetime
    image_url: str | None
    language: str | None
    country: str | None
    categories: list[str]
    score: float


class ArticleDetailOut(ArticleOut):
    summaries: list["SummaryOut"] = []


class SummaryOut(BaseModel):
    provider: str
    summary_text: str
    created_at: datetime
    grounded_citations: list[str]
    safety_flags: dict


class ArticleListOut(BaseModel):
    items: list[ArticleOut]
    page: int
    page_size: int
    total: int


class SourceOut(BaseModel):
    source: str
    count: int


class HealthOut(BaseModel):
    status: str
