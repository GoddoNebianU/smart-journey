import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.admin_auth import verify_api_key
from app.database import get_db
from app.models.attraction import Attraction
from app.models.route import Route, RouteAttraction
from app.schemas.data import (
    AttractionCreate,
    AttractionItem,
    AttractionListResponse,
    AttractionUpdate,
    CreateResponse,
    ImportAttractionsRequest,
    ImportResponse,
    ImportRoutesRequest,
    RouteAdminItem,
    RouteAdminListResponse,
    RouteCreate,
    RouteUpdate,
    StatusResponse,
)

router = APIRouter(prefix="/api/admin", tags=["admin-data"], dependencies=[Depends(verify_api_key)])


@router.get("/attractions", response_model=AttractionListResponse)
async def list_attractions(
    scenic_area_id: str = Query(...),
    search: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Attraction).where(Attraction.scenic_area_id == scenic_area_id)

    if search:
        stmt = stmt.where(Attraction.name.contains(search))

    stmt = stmt.order_by(Attraction.sort_order, Attraction.id)
    result = await db.execute(stmt)
    attractions = result.scalars().all()

    # tags 存储为 JSON 字符串，SQL LIKE 会误匹配子串（如 "山" 命中 "山庄"）。
    # 改为在 Python 层做精确 tag 匹配，景区级数据量小，安全可靠。
    if tag:
        attractions = [
            a for a in attractions
            if a.tags and tag in json.loads(a.tags)
        ]

    items = []
    for a in attractions:
        tags = json.loads(a.tags) if a.tags else []
        items.append({
            "id": a.id,
            "name": a.name,
            "position": a.position,
            "parameters": a.parameters,
            "function": a.function,
            "culture": a.culture,
            "description": a.description,
            "highlights": a.highlights,
            "show_info": a.show_info,
            "remarks": a.remarks,
            "tags": tags,
            "sort_order": a.sort_order,
            "is_active": a.is_active,
        })
    return {"attractions": items}


@router.post("/attractions", response_model=CreateResponse)
async def create_attraction(
    body: AttractionCreate,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.get(Attraction, body.id)
    if existing is not None:
        raise HTTPException(status_code=400, detail={"error": {"code": "DUPLICATE_ID", "message": "景点 ID 已存在"}})

    a = Attraction(
        id=body.id,
        scenic_area_id=scenic_area_id,
        name=body.name,
        position=body.position,
        parameters=body.parameters,
        function=body.function,
        culture=body.culture,
        description=body.description,
        highlights=body.highlights,
        show_info=body.show_info,
        remarks=body.remarks,
        tags=json.dumps(body.tags, ensure_ascii=False),
        sort_order=body.sort_order,
        is_active=body.is_active,
    )
    db.add(a)
    await db.commit()
    await db.refresh(a)
    return {"id": a.id, "name": a.name}


@router.put("/attractions/{attraction_id}", response_model=StatusResponse)
async def update_attraction(
    attraction_id: str,
    body: AttractionUpdate,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    a = await db.get(Attraction, attraction_id)
    if a is None or a.scenic_area_id != scenic_area_id:
        raise HTTPException(status_code=404, detail={"error": {"code": "NOT_FOUND", "message": "景点不存在"}})

    update_data = body.model_dump(exclude_unset=True)
    if "tags" in update_data and update_data["tags"] is not None:
        update_data["tags"] = json.dumps(update_data["tags"], ensure_ascii=False)

    for field, value in update_data.items():
        setattr(a, field, value)

    await db.commit()
    return {"status": "ok"}


@router.delete("/attractions/{attraction_id}", response_model=StatusResponse)
async def delete_attraction(
    attraction_id: str,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    a = await db.get(Attraction, attraction_id)
    if a is None or a.scenic_area_id != scenic_area_id:
        raise HTTPException(status_code=404, detail={"error": {"code": "NOT_FOUND", "message": "景点不存在"}})

    await db.execute(delete(RouteAttraction).where(RouteAttraction.attraction_id == attraction_id))
    await db.delete(a)
    await db.commit()
    return {"status": "ok"}


@router.post("/attractions/import", response_model=ImportResponse)
async def import_attractions(
    body: ImportAttractionsRequest,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    created = 0
    skipped = 0
    for item in body.attractions:
        existing = await db.get(Attraction, item.id)
        if existing is not None:
            skipped += 1
            continue
        a = Attraction(
            id=item.id,
            scenic_area_id=scenic_area_id,
            name=item.name,
            position=item.position,
            parameters=item.parameters,
            function=item.function,
            culture=item.culture,
            description=item.description,
            highlights=item.highlights,
            show_info=item.show_info,
            remarks=item.remarks,
            tags=json.dumps(item.tags, ensure_ascii=False),
            sort_order=item.sort_order,
            is_active=item.is_active,
        )
        db.add(a)
        created += 1
    await db.commit()
    return {"created": created, "skipped": skipped}


@router.get("/routes", response_model=RouteAdminListResponse)
async def admin_list_routes(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Route)
        .where(Route.scenic_area_id == scenic_area_id)
        .options(selectinload(Route.attractions))
        .order_by(Route.sort_order, Route.id)
    )
    result = await db.execute(stmt)
    routes = result.scalars().all()

    items = []
    for r in routes:
        tags = json.loads(r.tags) if r.tags else []
        assoc_ids = sorted(r.attractions, key=lambda ra: ra.sort_order)
        items.append({
            "id": r.id,
            "name": r.name,
            "tags": tags,
            "duration_hours": r.duration_hours,
            "description": r.description,
            "key_points": r.key_points,
            "attraction_ids": [ra.attraction_id for ra in assoc_ids],
            "sort_order": r.sort_order,
            "is_active": r.is_active,
        })
    return {"routes": items}


@router.post("/routes", response_model=CreateResponse)
async def create_route(
    body: RouteCreate,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.get(Route, body.id)
    if existing is not None:
        raise HTTPException(status_code=400, detail={"error": {"code": "DUPLICATE_ID", "message": "路线 ID 已存在"}})

    r = Route(
        id=body.id,
        scenic_area_id=scenic_area_id,
        name=body.name,
        tags=json.dumps(body.tags, ensure_ascii=False),
        duration_hours=body.duration_hours,
        description=body.description,
        key_points=body.key_points,
        sort_order=body.sort_order,
        is_active=body.is_active,
    )
    db.add(r)
    await db.flush()

    for idx, aid in enumerate(body.attraction_ids):
        db.add(RouteAttraction(route_id=body.id, attraction_id=aid, sort_order=idx))

    await db.commit()
    return {"id": r.id, "name": r.name}


@router.put("/routes/{route_id}", response_model=StatusResponse)
async def update_route(
    route_id: str,
    body: RouteUpdate,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    r = await db.get(Route, route_id)
    if r is None or r.scenic_area_id != scenic_area_id:
        raise HTTPException(status_code=404, detail={"error": {"code": "NOT_FOUND", "message": "路线不存在"}})

    update_data = body.model_dump(exclude_unset=True)
    attraction_ids = update_data.pop("attraction_ids", None)

    if "tags" in update_data and update_data["tags"] is not None:
        update_data["tags"] = json.dumps(update_data["tags"], ensure_ascii=False)

    for field, value in update_data.items():
        setattr(r, field, value)

    if attraction_ids is not None:
        await db.execute(delete(RouteAttraction).where(RouteAttraction.route_id == route_id))
        for idx, aid in enumerate(attraction_ids):
            db.add(RouteAttraction(route_id=route_id, attraction_id=aid, sort_order=idx))

    await db.commit()
    return {"status": "ok"}


@router.delete("/routes/{route_id}", response_model=StatusResponse)
async def delete_route(
    route_id: str,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    r = await db.get(Route, route_id)
    if r is None or r.scenic_area_id != scenic_area_id:
        raise HTTPException(status_code=404, detail={"error": {"code": "NOT_FOUND", "message": "路线不存在"}})

    await db.execute(delete(RouteAttraction).where(RouteAttraction.route_id == route_id))
    await db.delete(r)
    await db.commit()
    return {"status": "ok"}


@router.post("/routes/import", response_model=ImportResponse)
async def import_routes(
    body: ImportRoutesRequest,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    created = 0
    skipped = 0
    for item in body.routes:
        existing = await db.get(Route, item.id)
        if existing is not None:
            skipped += 1
            continue
        r = Route(
            id=item.id,
            scenic_area_id=scenic_area_id,
            name=item.name,
            tags=json.dumps(item.tags, ensure_ascii=False),
            duration_hours=item.duration_hours,
            description=item.description,
            key_points=item.key_points,
            sort_order=item.sort_order,
            is_active=item.is_active,
        )
        db.add(r)
        await db.flush()

        for idx, aid in enumerate(item.attraction_ids):
            db.add(RouteAttraction(route_id=item.id, attraction_id=aid, sort_order=idx))

        created += 1
    await db.commit()
    return {"created": created, "skipped": skipped}
