import json
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

import httpx
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.models import AvatarConfig, DailyStat, ScenicArea, Session

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
engine = create_async_engine(TEST_DB_URL, echo=False)
TestSession = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSession() as session:
        yield session


from fastapi import FastAPI

from app.api.admin_reports import router as reports_router

app = FastAPI()
app.include_router(reports_router)
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def seeded_area():
    async with TestSession() as db:
        area = ScenicArea(id="lingshan", name="灵山胜境")
        db.add(area)
        await db.commit()


def _auth_headers() -> dict:
    return {"Authorization": "Bearer test-key"}


class TestAuth:
    """Authentication tests for admin reports endpoints."""

    @pytest.mark.asyncio
    async def test_dashboard_without_auth_returns_401(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/admin/dashboard", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_sentiment_without_auth_returns_401(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/admin/reports/sentiment", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_keywords_without_auth_returns_401(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/admin/reports/keywords", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_avatar_without_auth_returns_401(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/admin/avatar", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 401


class TestDashboard:
    """Tests for GET /api/admin/dashboard."""

    @pytest_asyncio.fixture
    async def seeded_daily_stats(self, seeded_area):
        async with TestSession() as db:
            today = date.today()
            stat = DailyStat(
                id="stat-today",
                scenic_area_id="lingshan",
                date=today,
                total_sessions=10,
                total_messages=50,
                positive_count=35,
                negative_count=15,
                top_keywords=json.dumps([
                    {"word": "大佛", "count": 8},
                    {"word": "漂亮", "count": 6},
                ]),
            )
            db.add(stat)

            yesterday = today - timedelta(days=1)
            stat_y = DailyStat(
                id="stat-yesterday",
                scenic_area_id="lingshan",
                date=yesterday,
                total_sessions=8,
                total_messages=40,
                positive_count=30,
                negative_count=10,
            )
            db.add(stat_y)

            session_online = Session(
                id="sess-online",
                scenic_area_id="lingshan",
            )
            db.add(session_online)

            session_ended = Session(
                id="sess-ended",
                scenic_area_id="lingshan",
                ended_at=datetime.now(timezone.utc),
            )
            db.add(session_ended)

            await db.commit()

    @pytest.mark.asyncio
    async def test_dashboard_returns_today_and_trend(self, seeded_daily_stats):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/dashboard",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "today" in data
                assert "trend" in data
                assert data["today"]["sessions"] >= 1
                assert "online_visitors" in data["today"]
                assert "satisfaction" in data["today"]
                assert data["today"]["satisfaction"] == 0.7
                assert len(data["today"]["top_keywords"]) == 2
                assert len(data["trend"]) >= 1


class TestSentiment:
    """Tests for GET /api/admin/reports/sentiment."""

    @pytest_asyncio.fixture
    async def seeded_sentiment_stats(self, seeded_area):
        async with TestSession() as db:
            today = date.today()
            for i in range(7):
                d = today - timedelta(days=i)
                stat = DailyStat(
                    id=f"stat-sent-{i}",
                    scenic_area_id="lingshan",
                    date=d,
                    total_sessions=5,
                    total_messages=30,
                    positive_count=20,
                    negative_count=5,
                )
                db.add(stat)
            await db.commit()

    @pytest.mark.asyncio
    async def test_sentiment_returns_trend(self, seeded_sentiment_stats):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/reports/sentiment",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "trend" in data
                assert len(data["trend"]) == 7
                for item in data["trend"]:
                    assert "date" in item
                    assert "positive" in item
                    assert "negative" in item
                    assert "neutral" in item
                    assert item["positive"] == 20
                    assert item["negative"] == 5
                    assert item["neutral"] == 5


class TestKeywords:
    """Tests for GET /api/admin/reports/keywords."""

    @pytest_asyncio.fixture
    async def seeded_keyword_stats(self, seeded_area):
        async with TestSession() as db:
            today = date.today()
            stat = DailyStat(
                id="stat-kw-1",
                scenic_area_id="lingshan",
                date=today,
                total_sessions=5,
                total_messages=20,
                positive_count=15,
                negative_count=5,
                top_keywords=json.dumps([
                    {"word": "大佛", "count": 10},
                    {"word": "漂亮", "count": 5},
                ]),
            )
            db.add(stat)
            stat2 = DailyStat(
                id="stat-kw-2",
                scenic_area_id="lingshan",
                date=today - timedelta(days=1),
                total_sessions=3,
                total_messages=15,
                positive_count=10,
                negative_count=5,
                top_keywords=json.dumps([
                    {"word": "大佛", "count": 3},
                    {"word": "壮观", "count": 7},
                ]),
            )
            db.add(stat2)
            await db.commit()

    @pytest.mark.asyncio
    async def test_keywords_returns_aggregated_list(self, seeded_keyword_stats):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/reports/keywords",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "keywords" in data
                assert len(data["keywords"]) >= 2
                keyword_map = {kw["word"]: kw["count"] for kw in data["keywords"]}
                assert keyword_map["大佛"] == 13
                assert "壮观" in keyword_map


class TestGenerateReport:
    """Tests for POST /api/admin/reports/generate."""

    @pytest.mark.asyncio
    async def test_generate_report_returns_ai_content(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock_settings:
            mock_settings.admin_api_key = "test-key"
            with patch("app.services.analytics_service.generate_report") as mock_gen:
                mock_gen.return_value = "这是一份AI生成的感受度分析报告。"

                transport = httpx.ASGITransport(app=app)
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    resp = await client.post(
                        "/api/admin/reports/generate",
                        params={"scenic_area_id": "lingshan"},
                        json={"start_date": "2024-01-01", "end_date": "2024-01-31"},
                        headers=_auth_headers(),
                    )
                    assert resp.status_code == 200
                    data = resp.json()
                    assert "report" in data
                    assert "AI" in data["report"]
                    mock_gen.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_report_without_auth_returns_401(self, seeded_area):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/admin/reports/generate",
                params={"scenic_area_id": "lingshan"},
                json={"start_date": "2024-01-01", "end_date": "2024-01-31"},
            )
            assert resp.status_code == 401


class TestAvatar:
    """Tests for GET/PUT /api/admin/avatar."""

    @pytest.mark.asyncio
    async def test_get_avatar_no_config_returns_default(self, seeded_area):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/avatar",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["id"] == "default"
                assert data["is_active"] is True

    @pytest_asyncio.fixture
    async def seeded_avatar_config(self, seeded_area):
        async with TestSession() as db:
            config = AvatarConfig(
                id="av-config-1",
                scenic_area_id="lingshan",
                name="小灵",
                avatar_url="/static/avatar/test.png",
                voice_id="voice-001",
                voice_speed=1.2,
                is_active=True,
            )
            db.add(config)
            await db.commit()

    @pytest.mark.asyncio
    async def test_get_avatar_with_config_returns_actual(self, seeded_avatar_config):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/avatar",
                    params={"scenic_area_id": "lingshan"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["id"] == "av-config-1"
                assert data["name"] == "小灵"
                assert data["avatar_url"] == "/static/avatar/test.png"
                assert data["voice_id"] == "voice-001"
                assert data["voice_speed"] == 1.2
                assert data["is_active"] is True

    @pytest.mark.asyncio
    async def test_update_avatar_creates_new_config(self, seeded_area):
        """Update avatar when no config exists should create a new one."""
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/avatar",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "新形象", "voice_speed": 1.5},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["status"] == "ok"
                assert data["id"]

    @pytest.mark.asyncio
    async def test_update_avatar_updates_existing_config(self, seeded_avatar_config):
        """Update avatar when config exists should update it."""
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.put(
                    "/api/admin/avatar",
                    params={"scenic_area_id": "lingshan"},
                    json={"name": "更新名称"},
                    headers=_auth_headers(),
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["status"] == "ok"
                assert data["id"] == "av-config-1"
