from __future__ import annotations

from arq import cron

from app.db.session import async_session
from app.ingestion.adapters import HtmlAdapter, RssAdapter
from app.services.ingestion_service import ingest


async def scheduled_ingestion(ctx):
    async with async_session() as session:
        adapters = [
            RssAdapter("https://news.ycombinator.com/rss", "hn"),
            HtmlAdapter("https://example.com", "example"),
        ]
        total = 0
        for adapter in adapters:
            total += await ingest(adapter, session)
        return total


class WorkerSettings:
    functions = [scheduled_ingestion]
    cron_jobs = [cron(scheduled_ingestion, hour={0, 6, 12, 18})]
