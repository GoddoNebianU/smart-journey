from datetime import date
from unittest.mock import patch

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.models import DailyStat, InteractionLog, ScenicArea, Session
from app.services import analytics_service


@pytest_asyncio.fixture
async def seeded_interactions(db):
    area = ScenicArea(id="as-area", name="分析测试景区")
    db.add(area)
    await db.flush()

    sess = Session(id="as-sess-1", scenic_area_id="as-area", message_count=3)
    db.add(sess)
    await db.flush()

    log1 = InteractionLog(
        id="il-1", session_id="as-sess-1", role="user",
        content="灵山大佛太壮观了", sentiment="positive",
    )
    log2 = InteractionLog(
        id="il-2", session_id="as-sess-1", role="assistant",
        content="灵山大佛高88米", sentiment=None,
    )
    log3 = InteractionLog(
        id="il-3", session_id="as-sess-1", role="user",
        content="服务很差，很不满意", sentiment="negative",
    )
    db.add_all([log1, log2, log3])

    stat = DailyStat(
        id="ds-1", scenic_area_id="as-area", date=date.today(),
        total_sessions=1, total_messages=3,
        positive_count=1, negative_count=1,
    )
    db.add(stat)
    await db.commit()
    return stat


class TestGetDashboard:
    @pytest.mark.asyncio
    async def test_returns_stats(self, db, seeded_interactions):
        result = await analytics_service.get_dashboard(db, "as-area")
        assert result.today["total_sessions"] == 1
        assert result.today["total_messages"] == 3
        assert len(result.trend) == 7

    @pytest.mark.asyncio
    async def test_no_stats_returns_zeros(self, db):
        result = await analytics_service.get_dashboard(db, "no-area")
        assert result.today["total_sessions"] == 0
        assert result.today["total_messages"] == 0


class TestRunDailyAggregation:
    @pytest.mark.asyncio
    async def test_creates_daily_stat(self, db, seeded_interactions):
        from tests.conftest import TestSession

        with patch("app.services.analytics_service.async_session", TestSession):
            await analytics_service.run_daily_aggregation(target_date=date.today())

        async with TestSession() as verify_db:
            result = await verify_db.execute(
                select(DailyStat).where(
                    DailyStat.scenic_area_id == "as-area",
                    DailyStat.date == date.today(),
                )
            )
            stats = result.scalars().all()
            found = False
            for s in stats:
                if s.total_messages > 0:
                    found = True
                    break
            assert found


class TestExtractKeywords:
    def test_extracts_keywords(self):
        texts = ["灵山大佛非常壮观", "大佛的景色很好"]
        result = analytics_service._extract_keywords(texts, top_n=5)
        assert len(result) > 0
        assert all(isinstance(kw.word, str) for kw in result)
        assert all(kw.count > 0 for kw in result)
