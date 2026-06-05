from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_DATA_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "behavior_stats.json"
_cache: dict[str, Any] | None = None


def load_behavior_stats() -> dict[str, Any]:
    global _cache
    if _cache is None:
        if _DATA_PATH.exists():
            _cache = json.loads(_DATA_PATH.read_text(encoding="utf-8"))
        else:
            _cache = {"total_records": 0, "attractions": []}
    assert _cache is not None
    return _cache


def get_attraction_stats(name: str) -> dict[str, Any] | None:
    for a in load_behavior_stats()["attractions"]:
        if a["name"] == name:
            return a
    return None


def get_lingshan_stats() -> list[dict[str, Any]]:
    keywords = ("灵山", "拈花湾")
    return [a for a in load_behavior_stats()["attractions"] if any(k in a["name"] for k in keywords)]


def get_top_attractions(limit: int = 10) -> list[dict[str, Any]]:
    return sorted(
        load_behavior_stats()["attractions"],
        key=lambda a: a["visitor_count"],
        reverse=True,
    )[:limit]
