from datetime import date

import pytest
import pytest_asyncio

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
        assert result.today.sessions == 1
        assert result.today.satisfaction == 50.0
        assert len(result.trend) == 7

    @pytest.mark.asyncio
    async def test_no_stats_returns_zeros(self, db):
        result = await analytics_service.get_dashboard(db, "no-area")
        assert result.today.sessions == 0
        assert result.today.satisfaction == 0.0


class TestAnalyticsServiceHasNoAggregation:
    def test_run_daily_aggregation_removed(self):
        """run_daily_aggregation 已删除，日报聚合唯一实现迁移到 daily_aggregation 模块。"""
        assert not hasattr(analytics_service, "run_daily_aggregation")
        assert not hasattr(analytics_service, "_extract_keywords")

