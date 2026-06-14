from pydantic import BaseModel


class AdminVerifyRequest(BaseModel):
    api_key: str


class AttractionCreate(BaseModel):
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
    sort_order: int = 0
    is_active: bool = True


class AttractionUpdate(BaseModel):
    name: str | None = None
    position: str | None = None
    parameters: str | None = None
    function: str | None = None
    culture: str | None = None
    description: str | None = None
    highlights: str | None = None
    show_info: str | None = None
    remarks: str | None = None
    tags: list[str] | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class RouteCreate(BaseModel):
    id: str
    name: str
    tags: list[str] = []
    duration_hours: float | None = None
    description: str | None = None
    key_points: str | None = None
    attraction_ids: list[str] = []
    sort_order: int = 0
    is_active: bool = True


class RouteUpdate(BaseModel):
    name: str | None = None
    tags: list[str] | None = None
    duration_hours: float | None = None
    description: str | None = None
    key_points: str | None = None
    attraction_ids: list[str] | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class ImportAttractionsRequest(BaseModel):
    attractions: list[AttractionCreate]


class ImportRoutesRequest(BaseModel):
    routes: list[RouteCreate]


class AttractionItem(BaseModel):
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
    sort_order: int = 0
    is_active: bool = True


class AttractionListResponse(BaseModel):
    attractions: list[AttractionItem]


class CreateResponse(BaseModel):
    id: str
    name: str


class StatusResponse(BaseModel):
    status: str


class ImportResponse(BaseModel):
    created: int
    skipped: int


class RouteAdminItem(BaseModel):
    id: str
    name: str
    tags: list[str] = []
    duration_hours: float | None = None
    description: str | None = None
    key_points: str | None = None
    attraction_ids: list[str] = []
    sort_order: int = 0
    is_active: bool = True


class RouteAdminListResponse(BaseModel):
    routes: list[RouteAdminItem]
