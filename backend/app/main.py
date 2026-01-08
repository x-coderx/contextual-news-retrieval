from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import async_session
from app.ingestion.adapters import HtmlAdapter, RssAdapter
from app.models.article import Article, ArticleCategory, Summary
from app.observability.tracing import setup_tracing
from app.ranking.scoring import compute_score
from app.schemas.article import ArticleDetailOut, ArticleListOut, ArticleOut, HealthOut, SourceOut
from app.services.ingestion_service import ingest
from app.services.summarization import get_provider
from app.utils.cache import cache_get, cache_set
from app.utils.rate_limit import check_rate_limit

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("http_request_latency_seconds", "Request latency", ["path"])

app = FastAPI(title=settings.app_name, version="0.1.0")
setup_logging()
setup_tracing(app)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session


@app.middleware("http")
async def add_request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    if not await check_rate_limit(request):
        return Response(
            content=json.dumps({"error": "rate_limit", "request_id": request_id}),
            status_code=429,
            media_type="application/json",
        )
    start = datetime.now(timezone.utc)
    response = await call_next(request)
    duration = (datetime.now(timezone.utc) - start).total_seconds()
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code).inc()
    REQUEST_LATENCY.labels(request.url.path).observe(duration)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> Response:
    request_id = request.headers.get("X-Request-ID", "unknown")
    return Response(
        content=json.dumps({"error": exc.detail, "request_id": request_id}),
        status_code=exc.status_code,
        media_type="application/json",
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> Response:
    request_id = request.headers.get("X-Request-ID", "unknown")
    return Response(
        content=json.dumps({"error": "internal_error", "request_id": request_id}),
        status_code=500,
        media_type="application/json",
    )


@app.get("/health", response_model=HealthOut)
async def health() -> HealthOut:
    return HealthOut(status="ok")


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/v1/articles", response_model=ArticleListOut)
async def list_articles(
    category: str | None = None,
    source: str | None = None,
    lang: str | None = None,
    country: str | None = None,
    from_date: datetime | None = Query(None, alias="from"),
    to_date: datetime | None = Query(None, alias="to"),
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_session),
) -> ArticleListOut:
    query = select(Article).options(selectinload(Article.categories))
    if category:
        query = query.join(ArticleCategory).where(ArticleCategory.category == category)
    if source:
        query = query.where(Article.source == source)
    if lang:
        query = query.where(Article.language == lang)
    if country:
        query = query.where(Article.country == country)
    if from_date:
        query = query.where(Article.published_at >= from_date)
    if to_date:
        query = query.where(Article.published_at <= to_date)
    total = await session.scalar(select(func.count()).select_from(query.subquery()))
    result = await session.scalars(
        query.order_by(Article.published_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = []
    for article in result:
        score = compute_score(article.published_at, article.source)
        items.append(
            ArticleOut(
                id=article.id,
                title=article.title,
                description=article.description,
                content=article.content,
                url=article.url,
                source=article.source,
                author=article.author,
                published_at=article.published_at,
                image_url=article.image_url,
                language=article.language,
                country=article.country,
                categories=[c.category for c in article.categories],
                score=score,
            )
        )
    return ArticleListOut(items=items, page=page, page_size=page_size, total=total or 0)


@app.get("/v1/articles/{article_id}", response_model=ArticleDetailOut)
async def get_article(
    article_id: str,
    session: AsyncSession = Depends(get_session),
) -> ArticleDetailOut:
    article = await session.get(
        Article, article_id, options=[selectinload(Article.categories), selectinload(Article.summaries)]
    )
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    summaries = [
        {
            "provider": summary.provider,
            "summary_text": summary.summary_text,
            "created_at": summary.created_at,
            "grounded_citations": json.loads(summary.grounded_citations),
            "safety_flags": json.loads(summary.safety_flags),
        }
        for summary in article.summaries
    ]
    return ArticleDetailOut(
        id=article.id,
        title=article.title,
        description=article.description,
        content=article.content,
        url=article.url,
        source=article.source,
        author=article.author,
        published_at=article.published_at,
        image_url=article.image_url,
        language=article.language,
        country=article.country,
        categories=[c.category for c in article.categories],
        score=compute_score(article.published_at, article.source),
        summaries=summaries,
    )


@app.get("/v1/search", response_model=ArticleListOut)
async def search_articles(
    q: str,
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_session),
) -> ArticleListOut:
    cache_key = f"search:{q}:{page}:{page_size}"
    cached = await cache_get(cache_key)
    if cached:
        return ArticleListOut(**cached)
    query = select(Article).options(selectinload(Article.categories)).where(
        Article.title.ilike(f"%{q}%")
    )
    total = await session.scalar(select(func.count()).select_from(query.subquery()))
    result = await session.scalars(
        query.order_by(Article.published_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [
        ArticleOut(
            id=article.id,
            title=article.title,
            description=article.description,
            content=article.content,
            url=article.url,
            source=article.source,
            author=article.author,
            published_at=article.published_at,
            image_url=article.image_url,
            language=article.language,
            country=article.country,
            categories=[c.category for c in article.categories],
            score=compute_score(article.published_at, article.source),
        )
        for article in result
    ]
    payload = ArticleListOut(items=items, page=page, page_size=page_size, total=total or 0)
    await cache_set(cache_key, payload.model_dump(mode="json"))
    return payload


@app.get("/v1/trending", response_model=ArticleListOut)
async def trending(
    window_hours: int = 24,
    limit: int = 50,
    session: AsyncSession = Depends(get_session),
) -> ArticleListOut:
    cache_key = f"trending:{window_hours}:{limit}"
    cached = await cache_get(cache_key)
    if cached:
        return ArticleListOut(**cached)
    since = datetime.now(timezone.utc) - timedelta(hours=window_hours)
    query = select(Article).options(selectinload(Article.categories)).where(
        Article.published_at >= since
    )
    result = await session.scalars(query)
    items = []
    for article in result:
        items.append(
            ArticleOut(
                id=article.id,
                title=article.title,
                description=article.description,
                content=article.content,
                url=article.url,
                source=article.source,
                author=article.author,
                published_at=article.published_at,
                image_url=article.image_url,
                language=article.language,
                country=article.country,
                categories=[c.category for c in article.categories],
                score=compute_score(article.published_at, article.source),
            )
        )
    items.sort(key=lambda a: a.score, reverse=True)
    payload = ArticleListOut(items=items[:limit], page=1, page_size=limit, total=len(items))
    await cache_set(cache_key, payload.model_dump(mode="json"))
    return payload


@app.get("/v1/sources", response_model=list[SourceOut])
async def list_sources(session: AsyncSession = Depends(get_session)) -> list[SourceOut]:
    result = await session.execute(
        select(Article.source, func.count(Article.id)).group_by(Article.source)
    )
    return [SourceOut(source=row[0], count=row[1]) for row in result]


def _ensure_api_key(request: Request) -> None:
    if not settings.api_key:
        return
    if request.headers.get("X-API-Key") != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.post("/v1/admin/ingest")
async def run_ingestion(request: Request, session: AsyncSession = Depends(get_session)) -> dict:
    _ensure_api_key(request)
    adapters = [
        RssAdapter("https://news.ycombinator.com/rss", "hn"),
        HtmlAdapter("https://example.com", "example"),
    ]
    total = 0
    for adapter in adapters:
        total += await ingest(adapter, session)
    return {"ingested": total}


@app.post("/v1/articles/{article_id}/summarize")
async def summarize_article(article_id: str, session: AsyncSession = Depends(get_session)) -> dict:
    article = await session.get(Article, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    existing = await session.scalar(
        select(Summary).where(Summary.article_id == article.id).order_by(Summary.created_at.desc())
    )
    if existing:
        return {
            "provider": existing.provider,
            "summary_text": existing.summary_text,
            "created_at": existing.created_at,
            "grounded_citations": json.loads(existing.grounded_citations),
            "safety_flags": json.loads(existing.safety_flags),
        }
    provider = get_provider()
    result = await provider.summarize(article.title, article.content, article.url)
    summary = Summary(
        article_id=article.id,
        provider=result.provider,
        summary_text=result.summary_text,
        created_at=result.created_at,
        grounded_citations=json.dumps(result.grounded_citations),
        safety_flags=json.dumps(result.safety_flags),
    )
    session.add(summary)
    await session.commit()
    return {
        "provider": summary.provider,
        "summary_text": summary.summary_text,
        "created_at": summary.created_at,
        "grounded_citations": json.loads(summary.grounded_citations),
        "safety_flags": json.loads(summary.safety_flags),
    }
