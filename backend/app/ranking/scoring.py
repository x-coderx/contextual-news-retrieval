from __future__ import annotations

from datetime import datetime, timezone


SOURCE_WEIGHTS = {
    "default": 1.0,
    "trusted": 1.2,
}


def compute_score(published_at: datetime, source: str, now: datetime | None = None) -> float:
    now = now or datetime.now(timezone.utc)
    age_hours = max((now - published_at).total_seconds() / 3600, 0.0)
    decay = 1 / (1 + age_hours / 6)
    weight = SOURCE_WEIGHTS.get(source, SOURCE_WEIGHTS["default"])
    return round(decay * weight, 4)
