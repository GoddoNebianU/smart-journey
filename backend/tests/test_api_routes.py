import json
from unittest.mock import AsyncMock, patch

import httpx
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.models import Attraction, Route, RouteAttraction, ScenicArea

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
api_engine = create_async_engine(TEST_DB_URL, echo=False)
ApiSession = async_sessionmaker(api_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with ApiSession() as session:
        yield session


from fastapi import FastAPI

from app.api.admin_auth import router as auth_router
from app.api.admin_data import router as data_router
from app.api.routes import router as routes_router

app = FastAPI()
app.include_router(routes_router)
app.include_router(auth_router)
app.include_router(data_router)
app.dependency_overrides[get_db] = override_get_db


@app.get("/health")
async def health():
    return {"status": "ok"}


@pytest_asyncio.fixture(autouse=True)
async def setup_api_db():
    async with api_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with api_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def seeded_area():
    async with ApiSession() as db:
        area = ScenicArea(id="lingshan", name="灵山胜境")
        db.add(area)
        await db.flush()

        a1 = Attraction(
            id="att-1", scenic_area_id="lingshan", name="灵山大佛",
            tags='["宗教", "文化"]', is_active=True, sort_order=0,
        )
        a2 = Attraction(
            id="att-2", scenic_area_id="lingshan", name="九龙灌浴",
            tags='["表演"]', is_active=True, sort_order=1,
        )
        db.add_all([a1, a2])
        await db.flush()

        r1 = Route(
            id="route-1", scenic_area_id="lingshan", name="佛教文化游",
            tags='["宗教", "文化"]', duration_hours=3.0, is_active=True, sort_order=0,
        )
        db.add(r1)
        await db.flush()

        ra1 = RouteAttraction(route_id="route-1", attraction_id="att-1", sort_order=0)
        ra2 = RouteAttraction(route_id="route-1", attraction_id="att-2", sort_order=1)
        db.add_all([ra1, ra2])
        await db.commit()


class TestHealthEndpoint:
    @pytest.mark.asyncio
    async def test_health(self):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/health")
            assert resp.status_code == 200
            data = resp.json()
            assert data["status"] == "ok"


class TestPublicRoutes:
    @pytest.mark.asyncio
    async def test_list_routes(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/routes", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 200
            data = resp.json()
            assert "routes" in data
            assert len(data["routes"]) >= 1

    @pytest.mark.asyncio
    async def test_get_route_detail(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/routes/route-1",
                params={"scenic_area_id": "lingshan"},
            )
            assert resp.status_code == 200
            data = resp.json()
            assert data["route_id"] == "route-1"
            assert len(data["attractions"]) == 2

    @pytest.mark.asyncio
    async def test_get_route_404(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/routes/no-route",
                params={"scenic_area_id": "lingshan"},
            )
            assert resp.status_code == 404


class TestAdminAuth:
    @pytest.mark.asyncio
    async def test_verify_correct_key(self):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "correct-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/verify",
                    json={"api_key": "correct-key"},
                )
                assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_verify_incorrect_key(self):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "correct-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/verify",
                    json={"api_key": "wrong-key"},
                )
                assert resp.status_code == 401


class TestAdminEndpoints:
    @pytest.mark.asyncio
    async def test_admin_without_auth_returns_401(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get("/api/admin/attractions", params={"scenic_area_id": "lingshan"})
                assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_without_configured_key_returns_500(self, seeded_area):
        """admin_api_key 未配置时，管理端接口应返回 500 而非裸奔。"""
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = ""
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get("/api/admin/attractions", params={"scenic_area_id": "lingshan"})
                assert resp.status_code == 500

    @pytest.mark.asyncio
    async def test_admin_list_attractions(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "attractions" in data
                assert len(data["attractions"]) == 2

    @pytest.mark.asyncio
    async def test_admin_filter_attractions_by_tag_exact_match(self, seeded_area):
        """tag 过滤应做精确匹配：搜 "宗教" 命中标签含 "宗教" 的景点。"""
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "tag": "宗教"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                ids = [a["id"] for a in data["attractions"]]
                assert ids == ["att-1"]

    @pytest.mark.asyncio
    async def test_admin_filter_attractions_by_tag_no_substring_match(self, seeded_area):
        """tag 过滤不应做子串匹配：搜 "史" 不能命中标签 "历史" 之类的子串。

        seeded_area 中 att-1 标签为 ["宗教", "文化"]，无任何标签含 "史" 子串，
        应返回空列表。同时构造一个标签含 "文化" 的查询验证正向命中。
        """
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                # 子串 "化" 不应单独命中 "文化"
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "tag": "化"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                assert resp.json()["attractions"] == []

                # 精确 "文化" 应命中 att-1
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "tag": "文化"},
                    headers={"Authorization": "Bearer test-key"},
                )
                ids = [a["id"] for a in resp.json()["attractions"]]
                assert ids == ["att-1"]

    @pytest.mark.asyncio
    async def test_admin_create_attraction(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan"},
                    json={
                        "id": "att-new",
                        "name": "新景点",
                        "tags": ["新标签"],
                    },
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                assert resp.json()["id"] == "att-new"

    @pytest.mark.asyncio
    async def test_admin_list_routes(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "routes" in data
                assert len(data["routes"]) >= 1
