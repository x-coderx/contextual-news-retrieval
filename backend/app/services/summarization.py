from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.core.config import settings


@dataclass
class SummaryResult:
    provider: str
    summary_text: str
    grounded_citations: list[str]
    safety_flags: dict
    created_at: datetime


class SummaryProvider:
    async def summarize(self, title: str, content: str | None, url: str) -> SummaryResult:
        raise NotImplementedError


class LocalStubProvider(SummaryProvider):
    async def summarize(self, title: str, content: str | None, url: str) -> SummaryResult:
        summary_lines = [
            f"- {title}",
            "- Summary is generated locally for development.",
            "- Use ENABLE_LLM to enable external providers.",
            "\nWhat changed?\n- Placeholder update",
        ]
        return SummaryResult(
            provider="local-stub",
            summary_text="\n".join(summary_lines),
            grounded_citations=[url],
            safety_flags={"unsafe": False},
            created_at=datetime.utcnow(),
        )


class OpenAIProvider(SummaryProvider):
    def __init__(self, client):
        self.client = client

    async def summarize(self, title: str, content: str | None, url: str) -> SummaryResult:
        prompt = (
            "Summarize the following news article with bullet points, key entities, "
            "and a 'What changed?' section.\n\n"
            f"Title: {title}\nContent: {content}\n"
        )
        response = await self.client.responses.create(
            model="gpt-4.1-mini",
            input=prompt,
        )
        text = response.output_text
        return SummaryResult(
            provider="openai",
            summary_text=text,
            grounded_citations=[url],
            safety_flags={},
            created_at=datetime.utcnow(),
        )


def get_provider():
    if settings.enable_llm:
        try:
            from openai import AsyncOpenAI

            return OpenAIProvider(AsyncOpenAI())
        except ImportError:
            return LocalStubProvider()
    return LocalStubProvider()
