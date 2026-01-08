from __future__ import annotations

import hashlib


def normalize_text(value: str) -> str:
    return " ".join(value.lower().strip().split())


def fingerprint(title: str, source: str, content: str | None = None) -> str:
    seed = f"{normalize_text(title)}::{normalize_text(source)}"
    if content:
        seed += f"::{normalize_text(content)}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()
