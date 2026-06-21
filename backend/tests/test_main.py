"""覆盖 app/main.py 的根端点：/health、/api/scenic-areas、/api/audio/{filename}、CORS、lifespan。

测试模式参考 test_api_routes.py：httpx.AsyncClient + ASGITransport + 独立内存 DB 引擎。
ASGITransport 不触发 lifespan，因此不会调用真实的 init_db/build_index。
"""
from unittest.mock import AsyncMock, patch

import httpx
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.models import Attraction, ScenicArea

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
main_engine = create_async_engine(TEST_DB_URL, echo=False)
MainSession = async_sessionmaker(main_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with MainSession() as session:
        yield session


from app.main import app  # noqa: E402

app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_main_db():
    async with main_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with main_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def seeded_scenic_area():
    """插入一个景区 + 两个景点，用于验证 scenic-areas 列表与 attraction_count。"""
    async with MainSession() as db:
        area = ScenicArea(id="lingshan", name="灵山胜境", description="佛教文化景区")
        db.add(area)
        await db.flush()

        a1 = Attraction(
            id="att-1", scenic_area_id="lingshan", name="灵山大佛",
            is_active=True, sort_order=0,
        )
        a2 = Attraction(
            id="att-2", scenic_area_id="lingshan", name="九龙灌浴",
            is_active=True, sort_order=1,
        )
        db.add_all([a1, a2])
        await db.commit()


class TestHealthEndpoint:
    @pytest.mark.asyncio
    async def test_health(self):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/health")
            assert resp.status_code == 200
            assert resp.json() == {"status": "ok"}


class TestListScenicAreas:
    @pytest.mark.asyncio
    async def test_list_scenic_areas_with_data(self, seeded_scenic_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/scenic-areas")
            assert resp.status_code == 200
            data = resp.json()
            assert "areas" in data
            assert len(data["areas"]) == 1

            area = data["areas"][0]
            assert area["id"] == "lingshan"
            assert area["name"] == "灵山胜境"
            assert area["description"] == "佛教文化景区"
            # attraction_count 应等于该景区下景点数量
            assert area["attraction_count"] == 2

    @pytest.mark.asyncio
    async def test_list_scenic_areas_empty(self):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/scenic-areas")
            assert resp.status_code == 200
            assert resp.json() == {"areas": []}

    @pytest.mark.asyncio
    async def test_list_scenic_areas_zero_attractions(self):
        """景区存在但无景点时 attraction_count 为 0。"""
        async with MainSession() as db:
            area = ScenicArea(id="empty-area", name="空景区")
            db.add(area)
            await db.commit()

        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/scenic-areas")
            assert resp.status_code == 200
            data = resp.json()
            target = [a for a in data["areas"] if a["id"] == "empty-area"]
            assert len(target) == 1
            assert target[0]["attraction_count"] == 0


class TestServeAudio:
    @pytest.mark.asyncio
    async def test_serve_audio_file(self, tmp_path):
        """存在的音频文件返回 200 + audio/mpeg。"""
        audio_file = tmp_path / "intro.mp3"
        audio_file.write_bytes(b"fake mp3 content")

        with patch("app.main.AUDIO_DIR", tmp_path):
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get("/api/audio/intro.mp3")
                assert resp.status_code == 200
                assert resp.headers["content-type"] == "audio/mpeg"
                assert resp.content == b"fake mp3 content"

    @pytest.mark.asyncio
    async def test_serve_audio_not_found(self, tmp_path):
        """不存在的文件返回 404。"""
        with patch("app.main.AUDIO_DIR", tmp_path):
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get("/api/audio/nonexistent.mp3")
                assert resp.status_code == 404


class TestCors:
    @pytest.mark.asyncio
    async def test_cors_preflight(self):
        """OPTIONS 预检请求应返回 CORS 头（允许的 origin 被回显）。"""
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.options(
                "/health",
                headers={
                    "Origin": "http://localhost:5173",
                    "Access-Control-Request-Method": "GET",
                    "Access-Control-Request-Headers": "Content-Type",
                },
            )
            assert resp.status_code == 200
            assert resp.headers["access-control-allow-origin"] == "http://localhost:5173"
            assert "GET" in resp.headers["access-control-allow-methods"]
            assert resp.headers["access-control-allow-credentials"] == "true"

    @pytest.mark.asyncio
    async def test_cors_actual_response(self):
        """实际 GET 请求响应应携带回显的 Access-Control-Allow-Origin。"""
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/health",
                headers={"Origin": "http://localhost:5173"},
            )
            assert resp.status_code == 200
            assert resp.headers["access-control-allow-origin"] == "http://localhost:5173"

    @pytest.mark.asyncio
    async def test_cors_disallowed_origin_no_header(self):
        """不在允许列表中的 origin 不应回显 CORS 头。"""
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/health",
                headers={"Origin": "http://evil.example.com"},
            )
            assert resp.status_code == 200
            assert "access-control-allow-origin" not in resp.headers

    @pytest.mark.asyncio
    async def test_cors_no_origin_no_header(self):
        """无 Origin 请求头时不附加 CORS 头。"""
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/health")
            assert resp.status_code == 200
            assert "access-control-allow-origin" not in resp.headers


class TestLifespan:
    @pytest.mark.asyncio
    async def test_lifespan_calls_startup_and_shutdown(self, tmp_path):
        """lifespan 上下文管理器应调用 startup（进入）与 shutdown（退出）。"""
        from app.main import lifespan

        with patch("app.main.AUDIO_DIR", tmp_path), \
             patch("app.main.startup", new_callable=AsyncMock) as mock_startup, \
             patch("app.main.shutdown") as mock_shutdown:
            async with lifespan(app):
                mock_startup.assert_awaited_once()
            mock_shutdown.assert_called_once()
