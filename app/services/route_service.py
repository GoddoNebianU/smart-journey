import json
from pathlib import Path

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class RouteService:
    def __init__(self):
        self._routes = self._load_routes()

    def _load_routes(self) -> list[dict]:
        path = _DATA_DIR / "routes.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return []

    async def get_routes(
        self, category: str | None = None, duration: str | None = None
    ) -> list[dict]:
        routes = self._routes
        if category and category != "全部":
            routes = [r for r in routes if category in r["tags"]]
        if duration:
            routes = [r for r in routes if r["duration"] == duration]
        return routes

    async def get_route_detail(self, route_id: str) -> dict | None:
        routes = await self.get_routes()
        for r in routes:
            if r["id"] == route_id:
                return r
        return None
