from datetime import datetime, timedelta, timezone

from app.ranking.scoring import compute_score


def test_compute_score_decay():
    now = datetime.now(timezone.utc)
    recent = compute_score(now, "default", now=now)
    older = compute_score(now - timedelta(hours=12), "default", now=now)
    assert recent > older
