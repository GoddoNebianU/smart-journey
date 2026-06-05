import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/attractions", tags=["attractions"])

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "attractions.json"
_ATTRACTIONS: list[dict] | None = None


def _load_attractions() -> list[dict]:
    global _ATTRACTIONS
    if _ATTRACTIONS is None:
        _ATTRACTIONS = json.loads(_DATA_PATH.read_text(encoding="utf-8"))
    return _ATTRACTIONS


@router.get("")
async def list_attractions(category: str | None = None):
    attractions = _load_attractions()
    if category:
        return [a for a in attractions if a["category"] == category]
    return attractions


@router.get("/{attraction_id}")
async def get_attraction(attraction_id: str):
    for a in _load_attractions():
        if a["id"] == attraction_id:
            return a
    raise HTTPException(status_code=404, detail="Attraction not found")
