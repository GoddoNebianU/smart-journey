from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.route import RouteDetail, RouteListResponse
from app.services import rec_service

router = APIRouter(prefix="/api", tags=["routes"])


def _parse_tags(tags_str: str | None) -> list[str]:
    if not tags_str:
        return []
    return [t.strip() for t in tags_str.split(",") if t.strip()]


@router.get("/routes", response_model=RouteListResponse)
async def list_routes(
    scenic_area_id: str = Query(...),
    tags: str | None = Query(default=None),
    max_duration: float | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    user_tags = _parse_tags(tags) or None
    items = await rec_service.recommend(
        db,
        scenic_area_id=scenic_area_id,
        user_tags=user_tags,
        max_duration=max_duration,
    )
    return RouteListResponse(routes=items)


@router.get("/routes/{route_id}", response_model=RouteDetail)
async def get_route(
    route_id: str,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    detail = await rec_service.get_route_detail(db, route_id, scenic_area_id=scenic_area_id)
    if detail is None:
        raise HTTPException(status_code=404, detail={"error": {"code": "ROUTE_NOT_FOUND", "message": "路线不存在"}})
    return detail
