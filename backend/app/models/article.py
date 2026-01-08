from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CategoryEnum(str, Enum):
    politics = "politics"
    business = "business"
    tech = "tech"
    sports = "sports"
    entertainment = "entertainment"
    health = "health"
    science = "science"


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(512))
    description: Mapped[str | None] = mapped_column(Text())
    content: Mapped[str | None] = mapped_column(Text())
    url: Mapped[str] = mapped_column(String(1024), unique=True, index=True)
    source: Mapped[str] = mapped_column(String(255))
    author: Mapped[str | None] = mapped_column(String(255))
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    image_url: Mapped[str | None] = mapped_column(String(1024))
    language: Mapped[str | None] = mapped_column(String(32))
    country: Mapped[str | None] = mapped_column(String(32))

    categories: Mapped[list[ArticleCategory]] = relationship(
        "ArticleCategory", back_populates="article", cascade="all, delete-orphan"
    )
    fingerprint: Mapped[ArticleFingerprint | None] = relationship(
        "ArticleFingerprint", back_populates="article", cascade="all, delete-orphan"
    )
    summaries: Mapped[list[Summary]] = relationship(
        "Summary", back_populates="article", cascade="all, delete-orphan"
    )


class ArticleCategory(Base):
    __tablename__ = "article_categories"
    __table_args__ = (UniqueConstraint("article_id", "category", name="uq_article_category"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    article_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("articles.id"))
    category: Mapped[str] = mapped_column(String(64))

    article: Mapped[Article] = relationship("Article", back_populates="categories")


class ArticleFingerprint(Base):
    __tablename__ = "article_fingerprints"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    article_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("articles.id"))
    fingerprint: Mapped[str] = mapped_column(String(128), unique=True, index=True)

    article: Mapped[Article] = relationship("Article", back_populates="fingerprint")


class Summary(Base):
    __tablename__ = "summaries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    article_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("articles.id"))
    provider: Mapped[str] = mapped_column(String(128))
    summary_text: Mapped[str] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    grounded_citations: Mapped[str] = mapped_column(Text())
    safety_flags: Mapped[str] = mapped_column(Text())

    article: Mapped[Article] = relationship("Article", back_populates="summaries")
