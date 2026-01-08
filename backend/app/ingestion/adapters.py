from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

import httpx
from bs4 import BeautifulSoup
from dateutil import parser


@dataclass
class IngestedArticle:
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


class SourceAdapter(Protocol):
    async def fetch(self) -> list[IngestedArticle]:
        raise NotImplementedError


class RssAdapter:
    def __init__(self, feed_url: str, source: str):
        self.feed_url = feed_url
        self.source = source

    async def fetch(self) -> list[IngestedArticle]:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(self.feed_url)
            response.raise_for_status()
        soup = BeautifulSoup(response.text, "xml")
        items: list[IngestedArticle] = []
        for item in soup.find_all("item"):
            title = item.findtext("title") or ""
            link = item.findtext("link") or ""
            pub_date = item.findtext("pubDate") or item.findtext("published") or ""
            published_at = parser.parse(pub_date) if pub_date else datetime.utcnow()
            description = item.findtext("description")
            categories = [c.get_text() for c in item.find_all("category") if c.get_text()]
            items.append(
                IngestedArticle(
                    title=title,
                    description=description,
                    content=item.findtext("content:encoded"),
                    url=link,
                    source=self.source,
                    author=item.findtext("author"),
                    published_at=published_at,
                    image_url=None,
                    language=None,
                    country=None,
                    categories=categories,
                )
            )
        return items


class HtmlAdapter:
    def __init__(self, url: str, source: str):
        self.url = url
        self.source = source

    async def fetch(self) -> list[IngestedArticle]:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(self.url)
            response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        articles: list[IngestedArticle] = []
        for node in soup.find_all("article"):
            title = node.find("h1") or node.find("h2")
            link_tag = node.find("a", href=True)
            summary = node.find("p")
            if not title or not link_tag:
                continue
            articles.append(
                IngestedArticle(
                    title=title.get_text(strip=True),
                    description=summary.get_text(strip=True) if summary else None,
                    content=None,
                    url=link_tag["href"],
                    source=self.source,
                    author=None,
                    published_at=datetime.utcnow(),
                    image_url=None,
                    language=None,
                    country=None,
                    categories=[],
                )
            )
        return articles
