from __future__ import annotations

import json
from datetime import timedelta

from redis.asyncio import Redis

from app.core.config import settings


async def get_redis() -> Redis | None:
    if not settings.redis_url:
        return None
    return Redis.from_url(settings.redis_url, decode_responses=True)


async def cache_get(key: str) -> dict | None:
    redis = await get_redis()
    if not redis:
        return None
    data = await redis.get(key)
    return json.loads(data) if data else None


async def cache_set(key: str, value: dict, ttl_seconds: int = 300) -> None:
    redis = await get_redis()
    if not redis:
        return
    await redis.set(key, json.dumps(value), ex=timedelta(seconds=ttl_seconds))
