from __future__ import annotations

import json

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Attraction, Route, RouteAttraction
from app.schemas.route import AttractionBrief, RouteItem


def _parse_tags(tags_str: str | None) -> list[str]:
    if not tags_str:
        return []
    try:
        parsed = json.loads(tags_str)
        if isinstance(parsed, list):
            return [str(t) for t in parsed]
    except (json.JSONDecodeError, TypeError):
        pass
    return [t.strip() for t in tags_str.split(",") if t.strip()]


def _compute_score(route_tags: list[str], user_tags: list[str]) -> float:
    if not user_tags:
        return 0.0
    intersection = len(set(route_tags) & set(user_tags))
    return intersection / len(user_tags)


async def recommend(
    db: AsyncSession,
    scenic_area_id: str,
    user_tags: list[str] | None = None,
    max_duration: float | None = None,
) -> list[RouteItem]:
    stmt = (
        select(Route)
        .where(Route.scenic_area_id == scenic_area_id, Route.is_active == True)
        .order_by(Route.sort_order.asc())
    )
    result = await db.execute(stmt)
    routes = list(result.scalars().all())

    ra_stmt = (
        select(RouteAttraction, Attraction)
        .join(Attraction, RouteAttraction.attraction_id == Attraction.id)
        .where(
            RouteAttraction.route_id.in_([r.id for r in routes]),
            Attraction.is_active == True,
        )
        .order_by(RouteAttraction.sort_order.asc())
    )
    ra_result = await db.execute(ra_stmt)
    route_attractions: dict[str, list[AttractionBrief]] = {}
    for ra, attr in ra_result.all():
        route_attractions.setdefault(ra.route_id, []).append(
            AttractionBrief(
                id=attr.id,
                name=attr.name,
                position=attr.position,
                highlights=attr.highlights,
            )
        )

    items: list[RouteItem] = []
    for route in routes:
        if max_duration is not None and route.duration_hours is not None:
            if route.duration_hours > max_duration:
                continue

        route_tags = _parse_tags(route.tags)
        score = _compute_score(route_tags, user_tags or [])

        if user_tags and score == 0.0:
            continue

        items.append(
            RouteItem(
                route_id=route.id,
                name=route.name,
                tags=route_tags,
                duration_hours=route.duration_hours,
                description=route.description,
                match_score=score,
                attractions=route_attractions.get(route.id, []),
            )
        )

    if user_tags:
        route_order = {r.id: (r.sort_order or 0) for r in routes}
        items.sort(key=lambda x: (-(x.match_score or 0), route_order.get(x.route_id, 0)))

    logger.debug(f"推荐结果数量: scenic_area_id={scenic_area_id}, count={len(items)}")
    return items


async def get_route_detail(
    db: AsyncSession, route_id: str, scenic_area_id: str | None = None
) -> RouteItem | None:
    conditions = [Route.id == route_id, Route.is_active == True]
    if scenic_area_id is not None:
        conditions.append(Route.scenic_area_id == scenic_area_id)
    stmt = select(Route).where(*conditions)
    result = await db.execute(stmt)
    route = result.scalar_one_or_none()
    if route is None:
        return None

    ra_stmt = (
        select(Attraction)
        .join(RouteAttraction, RouteAttraction.attraction_id == Attraction.id)
        .where(RouteAttraction.route_id == route_id, Attraction.is_active == True)
        .order_by(RouteAttraction.sort_order.asc())
    )
    ra_result = await db.execute(ra_stmt)
    attractions = ra_result.scalars().all()

    from app.schemas.route import RouteDetail, AttractionDetail

    attraction_details = [
        AttractionDetail(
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
            tags=_parse_tags(a.tags),
        )
        for a in attractions
    ]

    return RouteDetail(
        route_id=route.id,
        name=route.name,
        tags=_parse_tags(route.tags),
        duration_hours=route.duration_hours,
        description=route.description,
        key_points=route.key_points,
        attractions=attraction_details,
    )
