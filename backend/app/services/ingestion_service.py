from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ingestion.adapters import IngestedArticle, SourceAdapter
from app.models.article import Article, ArticleCategory, ArticleFingerprint
from app.utils.dedup import fingerprint


async def ingest(adapter: SourceAdapter, session: AsyncSession) -> int:
    items = await adapter.fetch()
    created = 0
    for item in items:
        if not item.url:
            continue
        existing = await session.scalar(select(Article).where(Article.url == item.url))
        if existing:
            continue
        fp = fingerprint(item.title, item.source, item.content)
        existing_fp = await session.scalar(
            select(ArticleFingerprint).where(ArticleFingerprint.fingerprint == fp)
        )
        if existing_fp:
            continue
        article = Article(
            title=item.title,
            description=item.description,
            content=item.content,
            url=item.url,
            source=item.source,
            author=item.author,
            published_at=item.published_at,
            image_url=item.image_url,
            language=item.language,
            country=item.country,
        )
        article.categories = [ArticleCategory(category=c) for c in item.categories]
        article.fingerprint = ArticleFingerprint(fingerprint=fp)
        session.add(article)
        created += 1
    await session.commit()
    return created
