from __future__ import annotations

from datetime import datetime, timezone

from fastapi import Request
from redis.exceptions import ConnectionError as RedisConnectionError

from app.core.config import settings
from app.utils.cache import get_redis


async def check_rate_limit(request: Request) -> bool:
    redis = await get_redis()
    if not redis:
        return True
    now = datetime.now(timezone.utc)
    client_host = request.client.host if request.client else "unknown"
    key = f"rate:{client_host}:{now:%Y%m%d%H%M}"
    try:
        current = await redis.incr(key)
        if current == 1:
            await redis.expire(key, 60)
        return current <= settings.rate_limit_per_minute
    except RedisConnectionError:
        return True
