import pytest
import pytest_asyncio

from app.models import Attraction, Route, RouteAttraction, ScenicArea
from app.services import rec_service


@pytest_asyncio.fixture
async def seeded_db(db):
    area = ScenicArea(id="lingshan", name="灵山胜境")
    db.add(area)
    await db.flush()

    a1 = Attraction(
        id="att-1", scenic_area_id="lingshan", name="灵山大佛",
        tags="宗教,文化", is_active=True, sort_order=0,
    )
    a2 = Attraction(
        id="att-2", scenic_area_id="lingshan", name="九龙灌浴",
        tags="表演,文化", is_active=True, sort_order=1,
    )
    a3 = Attraction(
        id="att-3", scenic_area_id="lingshan", name="梵宫",
        tags="宗教,艺术", is_active=True, sort_order=2,
    )
    db.add_all([a1, a2, a3])
    await db.flush()

    r1 = Route(
        id="route-1", scenic_area_id="lingshan", name="佛教文化游",
        tags="宗教,文化", duration_hours=3.0, is_active=True, sort_order=0,
    )
    r2 = Route(
        id="route-2", scenic_area_id="lingshan", name="亲子休闲游",
        tags="休闲,亲子", duration_hours=4.0, is_active=True, sort_order=1,
    )
    r3 = Route(
        id="route-3", scenic_area_id="lingshan", name="精华线路",
        tags="宗教,艺术", duration_hours=2.0, is_active=True, sort_order=2,
    )
    db.add_all([r1, r2, r3])
    await db.flush()

    ra1 = RouteAttraction(route_id="route-1", attraction_id="att-1", sort_order=0)
    ra2 = RouteAttraction(route_id="route-1", attraction_id="att-3", sort_order=1)
    ra3 = RouteAttraction(route_id="route-2", attraction_id="att-2", sort_order=0)
    ra4 = RouteAttraction(route_id="route-3", attraction_id="att-1", sort_order=0)
    ra5 = RouteAttraction(route_id="route-3", attraction_id="att-3", sort_order=1)
    db.add_all([ra1, ra2, ra3, ra4, ra5])
    await db.commit()
    return db


class TestRecommend:
    @pytest.mark.asyncio
    async def test_matching_tags_returns_scored(self, seeded_db):
        results = await rec_service.recommend(seeded_db, "lingshan", user_tags=["宗教"])
        assert len(results) > 0
        for item in results:
            assert item.match_score > 0
        assert any(r.name == "佛教文化游" for r in results)
        assert any(r.name == "精华线路" for r in results)

    @pytest.mark.asyncio
    async def test_no_matching_tags_returns_empty(self, seeded_db):
        results = await rec_service.recommend(seeded_db, "lingshan", user_tags=["不存在"])
        assert len(results) == 0

    @pytest.mark.asyncio
    async def test_no_user_tags_returns_all(self, seeded_db):
        results = await rec_service.recommend(seeded_db, "lingshan")
        assert len(results) == 3
        for item in results:
            assert item.match_score == 0.0

    @pytest.mark.asyncio
    async def test_max_duration_filter(self, seeded_db):
        results = await rec_service.recommend(
            seeded_db, "lingshan", user_tags=None, max_duration=2.5
        )
        for item in results:
            assert item.duration_hours <= 2.5


class TestGetRouteDetail:
    @pytest.mark.asyncio
    async def test_returns_route_with_attractions(self, seeded_db):
        detail = await rec_service.get_route_detail(seeded_db, "route-1")
        assert detail is not None
        assert detail.route_id == "route-1"
        assert detail.name == "佛教文化游"
        assert len(detail.attractions) == 2

    @pytest.mark.asyncio
    async def test_nonexistent_route(self, seeded_db):
        detail = await rec_service.get_route_detail(seeded_db, "no-route")
        assert detail is None
