import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.database import get_db
from app.models.attraction import Attraction
from app.models.route import Route, RouteAttraction
from app.schemas.route import (
    AttractionBrief,
    AttractionDetail,
    RouteDetail,
    RouteItem,
    RouteListResponse,
)

router = APIRouter(prefix="/api", tags=["routes"])


def _parse_tags(tags_str: str | None) -> list[str] | None:
    if not tags_str:
        return None
    return [t.strip() for t in tags_str.split(",") if t.strip()]


def _attraction_to_brief(a: Attraction) -> AttractionBrief:
    return AttractionBrief(
        id=a.id,
        name=a.name,
        position=a.position,
        highlights=a.highlights,
    )


def _attraction_to_detail(a: Attraction) -> AttractionDetail:
    tags = json.loads(a.tags) if a.tags else []
    return AttractionDetail(
        id=a.id,
        name=a.name,
        position=a.position,
        parameters=a.parameters,
        function=a.function,
        culture=a.culture,
        description=a.description,
        highlights=a.highlights,
        show_info=a.show_info,
        remarks=a.remarks,
        tags=tags,
    )


def _route_to_item(r: Route, score: float | None = None) -> RouteItem:
    tags = json.loads(r.tags) if r.tags else []
    sorted_assocs = sorted(r.attractions, key=lambda ra: ra.sort_order)
    return RouteItem(
        route_id=r.id,
        name=r.name,
        tags=tags,
        duration_hours=r.duration_hours,
        description=r.description,
        match_score=score,
        attractions=[_attraction_to_brief(ra.attraction) for ra in sorted_assocs],
    )


@router.get("/routes", response_model=RouteListResponse)
async def list_routes(
    scenic_area_id: str = Query(default=...),
    tags: str | None = Query(default=None),
    max_duration: float | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    area_id = scenic_area_id or settings.scenic_area_id

    stmt = (
        select(Route)
        .where(Route.scenic_area_id == area_id, Route.is_active == True)
        .options(selectinload(Route.attractions).selectinload(RouteAttraction.attraction))
        .order_by(Route.sort_order, Route.id)
    )
    result = await db.execute(stmt)
    routes = result.scalars().all()

    filter_tags = _parse_tags(tags)

    items: list[RouteItem] = []
    for r in routes:
        if max_duration is not None and r.duration_hours is not None and r.duration_hours > max_duration:
            continue

        score = None
        if filter_tags:
            route_tags = json.loads(r.tags) if r.tags else []
            if not route_tags:
                continue
            overlap = len(set(route_tags) & set(filter_tags))
            if overlap == 0:
                continue
            score = round(overlap / len(set(filter_tags) | set(route_tags)), 2)

        items.append(_route_to_item(r, score))

    items.sort(key=lambda x: x.match_score if x.match_score is not None else -1, reverse=True)

    return RouteListResponse(routes=items)


@router.get("/routes/{route_id}", response_model=RouteDetail)
async def get_route(
    route_id: str,
    scenic_area_id: str = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    area_id = scenic_area_id or settings.scenic_area_id

    stmt = (
        select(Route)
        .where(Route.id == route_id, Route.scenic_area_id == area_id, Route.is_active == True)
        .options(selectinload(Route.attractions).selectinload(RouteAttraction.attraction))
    )
    result = await db.execute(stmt)
    route = result.scalar_one_or_none()

    if route is None:
        raise HTTPException(status_code=404, detail={"error": {"code": "ROUTE_NOT_FOUND", "message": "路线不存在"}})

    tags = json.loads(route.tags) if route.tags else []
    sorted_assocs = sorted(route.attractions, key=lambda ra: ra.sort_order)

    return RouteDetail(
        route_id=route.id,
        name=route.name,
        tags=tags,
        duration_hours=route.duration_hours,
        description=route.description,
        key_points=route.key_points,
        attractions=[_attraction_to_detail(ra.attraction) for ra in sorted_assocs],
    )
