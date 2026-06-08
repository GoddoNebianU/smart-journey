from pydantic import BaseModel


class AttractionBrief(BaseModel):
    id: str
    name: str
    position: str | None = None
    highlights: str | None = None


class RouteItem(BaseModel):
    route_id: str
    name: str
    tags: list[str]
    duration_hours: float | None = None
    description: str | None = None
    match_score: float | None = None
    attractions: list[AttractionBrief] = []


class RouteListResponse(BaseModel):
    routes: list[RouteItem]


class AttractionDetail(BaseModel):
    id: str
    name: str
    position: str | None = None
    parameters: str | None = None
    function: str | None = None
    culture: str | None = None
    description: str | None = None
    highlights: str | None = None
    show_info: str | None = None
    remarks: str | None = None
    tags: list[str] = []


class RouteDetail(RouteItem):
    key_points: str | None = None
    attractions: list[AttractionDetail] = []


class RouteQueryParams(BaseModel):
    scenic_area_id: str
    tags: str | None = None
    max_duration: float | None = None
