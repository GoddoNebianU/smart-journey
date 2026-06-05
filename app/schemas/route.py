from pydantic import BaseModel


class RouteStop(BaseModel):
    order: int
    attraction_id: str
    name: str
    stay_minutes: int
    highlight: str
    narration: str


class RouteRecommendOut(BaseModel):
    title: str
    duration: str
    description: str
    stops: list[RouteStop]
    tips: list[str]


class RouteRecommendRequest(BaseModel):
    interests: list[str] | None = None
    duration_hours: float = 4.0
    group_type: str = "general"
    season: str = "spring"
