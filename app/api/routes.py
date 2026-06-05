from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_route_service
from app.services.route_service import RouteService
from app.utils.logging import logger

router = APIRouter(prefix="/api/routes", tags=["routes"])


@router.get("")
async def list_routes(
    category: str | None = None,
    duration: str | None = None,
    service: RouteService = Depends(get_route_service),
):
    routes = await service.get_routes(category=category, duration=duration)
    logger.debug(f"List routes: category={category}, duration={duration}, count={len(routes)}")
    return routes


@router.get("/recommend")
async def recommend_route(
    interests: list[str] | None = None,
    duration_hours: float = 4.0,
    group_type: str = "general",
    season: str = "spring",
    service: RouteService = Depends(get_route_service),
):
    duration_map = {2.0: "2小时", 3.0: "3小时", 4.0: "4小时", 6.0: "6小时"}
    duration = duration_map.get(duration_hours)
    routes = await service.get_routes(
        category=interests[0] if interests else None,
        duration=duration,
    )
    if routes:
        logger.info(f"Recommend route: {routes[0]['name']} for interests={interests}")
        return {"route": routes[0]}
    all_routes = await service.get_routes()
    logger.info("Recommend fallback route")
    return {"route": all_routes[0] if all_routes else None}


@router.get("/{route_id}")
async def get_route(
    route_id: str,
    service: RouteService = Depends(get_route_service),
):
    route = await service.get_route_detail(route_id)
    if route is None:
        logger.warning(f"Route not found: {route_id}")
        raise HTTPException(status_code=404, detail="Route not found")
    return route
