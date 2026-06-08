import json

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.models import Attraction, Route, RouteAttraction, ScenicArea


class TestScenicAreaModel:
    @pytest_asyncio.fixture
    async def area(self, db):
        area = ScenicArea(id="test", name="测试景区")
        db.add(area)
        await db.commit()
        return area

    @pytest.mark.asyncio
    async def test_create_and_read(self, db, area):
        result = await db.execute(select(ScenicArea).where(ScenicArea.id == "test"))
        found = result.scalar_one()
        assert found.name == "测试景区"

    @pytest.mark.asyncio
    async def test_default_is_active(self, db, area):
        result = await db.execute(select(ScenicArea).where(ScenicArea.id == "test"))
        found = result.scalar_one()
        assert found.is_active is True


class TestAttractionModel:
    @pytest.mark.asyncio
    async def test_create_with_tags(self, db):
        area = ScenicArea(id="t1", name="景区1")
        db.add(area)
        await db.flush()

        attraction = Attraction(
            id="A-001",
            scenic_area_id="t1",
            name="测试景点",
            tags=json.dumps(["宗教", "历史"], ensure_ascii=False),
            sort_order=1,
        )
        db.add(attraction)
        await db.commit()

        result = await db.execute(select(Attraction).where(Attraction.id == "A-001"))
        found = result.scalar_one()
        assert found.name == "测试景点"
        tags = json.loads(found.tags)
        assert "宗教" in tags


class TestRouteModel:
    @pytest.mark.asyncio
    async def test_route_with_attractions(self, db):
        area = ScenicArea(id="t2", name="景区2")
        db.add(area)
        await db.flush()

        a1 = Attraction(id="A2-001", scenic_area_id="t2", name="景点1")
        a2 = Attraction(id="A2-002", scenic_area_id="t2", name="景点2")
        db.add_all([a1, a2])
        await db.flush()

        route = Route(id="R-001", scenic_area_id="t2", name="测试路线", duration_hours=3.0)
        db.add(route)
        await db.flush()

        ra1 = RouteAttraction(route_id="R-001", attraction_id="A2-001", sort_order=0)
        ra2 = RouteAttraction(route_id="R-001", attraction_id="A2-002", sort_order=1)
        db.add_all([ra1, ra2])
        await db.commit()

        result = await db.execute(
            select(RouteAttraction).where(RouteAttraction.route_id == "R-001")
        )
        associations = result.scalars().all()
        assert len(associations) == 2
