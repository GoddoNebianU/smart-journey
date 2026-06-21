"""Tests for app/api/admin_data.py CRUD endpoints.

覆盖 list/create/update/delete/import 端点的各分支，以及 search 与 tag 过滤。
参考 test_api_routes.py 的 httpx + ASGITransport 模式。
"""
from unittest.mock import patch

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.admin_data import router as data_router
from app.database import Base, get_db
from app.models import Attraction, Route, RouteAttraction, ScenicArea

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
admin_engine = create_async_engine(TEST_DB_URL, echo=False)
AdminSession = async_sessionmaker(admin_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with AdminSession() as session:
        yield session


app = FastAPI()
app.include_router(data_router)
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with admin_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with admin_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def seeded_area():
    """插入景区、两个景点（带不同 tags）、一条路线（关联两个景点）。"""
    async with AdminSession() as db:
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


def _auth_headers() -> dict:
    return {"Authorization": "Bearer test-key"}


def _auth_ctx():
    """统一 admin_auth.settings 的 patch 上下文。"""
    return patch("app.api.admin_auth.settings")


class TestListAttractions:
    @pytest.mark.asyncio
    async def test_list_with_search_filter(self, seeded_area):
        """search 参数应做名字子串过滤。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "search": "大佛"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                ids = [a["id"] for a in resp.json()["attractions"]]
                assert ids == ["att-1"]

    @pytest.mark.asyncio
    async def test_list_search_no_match(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "search": "不存在的景点"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json()["attractions"] == []

    @pytest.mark.asyncio
    async def test_list_returns_empty_for_other_scenic_area(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "other-area"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json()["attractions"] == []


class TestCreateAttraction:
    @pytest.mark.asyncio
    async def test_create_attraction_success(self, seeded_area):
        with _auth_ctx() as mock:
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
                        "position": "116.0, 40.0",
                        "is_active": True,
                    },
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data == {"id": "att-new", "name": "新景点"}

    @pytest.mark.asyncio
    async def test_create_attraction_duplicate_id_returns_400(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan"},
                    json={"id": "att-1", "name": "重复景点"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 400
                assert resp.json()["detail"]["error"]["code"] == "DUPLICATE_ID"


class TestUpdateAttraction:
    @pytest.mark.asyncio
    async def test_update_attraction_success(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/attractions/att-1",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "大佛改名", "is_active": False},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"status": "ok"}

                # 验证更新生效
                list_resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                items = {a["id"]: a for a in list_resp.json()["attractions"]}
                assert items["att-1"]["name"] == "大佛改名"
                assert items["att-1"]["is_active"] is False

    @pytest.mark.asyncio
    async def test_update_attraction_with_tags(self, seeded_area):
        """更新 tags 字段应正确写入 JSON 字符串。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/attractions/att-1",
                    params={"scenic_area_id": "lingshan"},
                    json={"tags": ["新标签1", "新标签2"]},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200

                list_resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan", "tag": "新标签1"},
                    headers=_auth_headers(),
                )
                ids = [a["id"] for a in list_resp.json()["attractions"]]
                assert ids == ["att-1"]

    @pytest.mark.asyncio
    async def test_update_attraction_not_found_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/attractions/not-exist",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "新名"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404
                assert resp.json()["detail"]["error"]["code"] == "NOT_FOUND"

    @pytest.mark.asyncio
    async def test_update_attraction_wrong_scenic_area_returns_404(self, seeded_area):
        """attraction 存在但属于其他景区时应返回 404。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/attractions/att-1",
                    params={"scenic_area_id": "other-area"},
                    json={"name": "新名"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404


class TestDeleteAttraction:
    @pytest.mark.asyncio
    async def test_delete_attraction_success(self, seeded_area):
        """删除景点同时应清理 RouteAttraction 关联。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/attractions/att-1",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"status": "ok"}

                # 确认列表中已无该景点
                list_resp = await client.get(
                    "/api/admin/attractions",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                ids = [a["id"] for a in list_resp.json()["attractions"]]
                assert "att-1" not in ids

                # 确认 RouteAttraction 关联已被清理
                async with AdminSession() as db:
                    from sqlalchemy import select
                    ras = (await db.execute(
                        select(RouteAttraction).where(RouteAttraction.attraction_id == "att-1")
                    )).scalars().all()
                    assert ras == []

    @pytest.mark.asyncio
    async def test_delete_attraction_not_found_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/attractions/not-exist",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_attraction_wrong_scenic_area_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/attractions/att-1",
                    params={"scenic_area_id": "other-area"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404


class TestImportAttractions:
    @pytest.mark.asyncio
    async def test_import_creates_and_skips_duplicates(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/attractions/import",
                    params={"scenic_area_id": "lingshan"},
                    json={
                        "attractions": [
                            {"id": "att-1", "name": "已存在景点"},  # 应被跳过
                            {"id": "att-imp-1", "name": "导入景点1", "tags": ["A"]},
                            {"id": "att-imp-2", "name": "导入景点2", "tags": ["B"]},
                        ]
                    },
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data == {"created": 2, "skipped": 1}

    @pytest.mark.asyncio
    async def test_import_empty_list(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/attractions/import",
                    params={"scenic_area_id": "lingshan"},
                    json={"attractions": []},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"created": 0, "skipped": 0}


class TestCreateRoute:
    @pytest.mark.asyncio
    async def test_create_route_success(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    json={
                        "id": "route-new",
                        "name": "新路线",
                        "tags": ["新路线"],
                        "attraction_ids": ["att-1", "att-2"],
                        "duration_hours": 2.5,
                    },
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data == {"id": "route-new", "name": "新路线"}

                # 确认关联已写入
                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                routes = {r["id"]: r for r in list_resp.json()["routes"]}
                assert routes["route-new"]["attraction_ids"] == ["att-1", "att-2"]

    @pytest.mark.asyncio
    async def test_create_route_duplicate_id_returns_400(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    json={"id": "route-1", "name": "重复路线"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 400
                assert resp.json()["detail"]["error"]["code"] == "DUPLICATE_ID"


class TestUpdateRoute:
    @pytest.mark.asyncio
    async def test_update_route_success(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "路线改名", "duration_hours": 4.0},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"status": "ok"}

                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                routes = {r["id"]: r for r in list_resp.json()["routes"]}
                assert routes["route-1"]["name"] == "路线改名"
                assert routes["route-1"]["duration_hours"] == 4.0

    @pytest.mark.asyncio
    async def test_update_route_with_tags(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "lingshan"},
                    json={"tags": ["新路线标签"]},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200

                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                routes = {r["id"]: r for r in list_resp.json()["routes"]}
                assert routes["route-1"]["tags"] == ["新路线标签"]

    @pytest.mark.asyncio
    async def test_update_route_replaces_attraction_ids(self, seeded_area):
        """更新 attraction_ids 应替换原有关联。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "lingshan"},
                    json={"attraction_ids": ["att-2"]},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200

                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                routes = {r["id"]: r for r in list_resp.json()["routes"]}
                # 只剩一个关联
                assert routes["route-1"]["attraction_ids"] == ["att-2"]

    @pytest.mark.asyncio
    async def test_update_route_not_found_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/routes/not-exist",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "新名"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_update_route_wrong_scenic_area_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "other-area"},
                    json={"name": "新名"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404


class TestDeleteRoute:
    @pytest.mark.asyncio
    async def test_delete_route_success(self, seeded_area):
        """删除路线同时应清理 RouteAttraction 关联。"""
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"status": "ok"}

                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                ids = [r["id"] for r in list_resp.json()["routes"]]
                assert "route-1" not in ids

                # 确认 RouteAttraction 关联已被清理
                async with AdminSession() as db:
                    from sqlalchemy import select
                    ras = (await db.execute(
                        select(RouteAttraction).where(RouteAttraction.route_id == "route-1")
                    )).scalars().all()
                    assert ras == []

    @pytest.mark.asyncio
    async def test_delete_route_not_found_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/routes/not-exist",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_route_wrong_scenic_area_returns_404(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/routes/route-1",
                    params={"scenic_area_id": "other-area"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 404


class TestImportRoutes:
    @pytest.mark.asyncio
    async def test_import_routes_creates_and_skips_duplicates(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/routes/import",
                    params={"scenic_area_id": "lingshan"},
                    json={
                        "routes": [
                            {"id": "route-1", "name": "已存在路线"},  # 跳过
                            {"id": "route-imp-1", "name": "导入路线1", "attraction_ids": ["att-1"]},
                            {"id": "route-imp-2", "name": "导入路线2", "attraction_ids": ["att-1", "att-2"]},
                        ]
                    },
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"created": 2, "skipped": 1}

                # 确认新路线关联写入
                list_resp = await client.get(
                    "/api/admin/routes",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                routes = {r["id"]: r for r in list_resp.json()["routes"]}
                assert routes["route-imp-1"]["attraction_ids"] == ["att-1"]
                assert routes["route-imp-2"]["attraction_ids"] == ["att-1", "att-2"]

    @pytest.mark.asyncio
    async def test_import_routes_empty_list(self, seeded_area):
        with _auth_ctx() as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.post(
                    "/api/admin/routes/import",
                    params={"scenic_area_id": "lingshan"},
                    json={"routes": []},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                assert resp.json() == {"created": 0, "skipped": 0}
