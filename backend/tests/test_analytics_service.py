from datetime import date, timedelta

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


class TestComputeSatisfaction:
    """满意率公共公式：消除 admin_reports 中的重复实现。"""

    def test_all_positive(self):
        assert analytics_service.compute_satisfaction(10, 0) == 1.0

    def test_half_positive(self):
        assert analytics_service.compute_satisfaction(1, 1) == 0.5

    def test_no_feedback(self):
        assert analytics_service.compute_satisfaction(0, 0) == 0.0

    def test_round_to_two_decimals(self):
        # 35 / 50 = 0.7
        assert analytics_service.compute_satisfaction(35, 15) == 0.7


class TestGetDashboard:
    @pytest.mark.asyncio
    async def test_returns_stats(self, db, seeded_interactions):
        result = await analytics_service.get_dashboard(db, "as-area")
        # 今日 sessions 来自 Session 表的当天计数（seeded 1 个会话）
        assert result.today.sessions == 1
        # 满意率 1/(1+1) = 0.5（0-1 范围，与 admin 端点一致）
        assert result.today.satisfaction == 0.5
        # trend 只包含有数据的天，seeded 只有今天
        assert len(result.trend) == 1
        assert result.trend[0].satisfaction == 0.5
        # online_visitors 来自未结束会话
        assert result.today.online_visitors >= 1

    @pytest.mark.asyncio
    async def test_no_stats_returns_zeros(self, db):
        result = await analytics_service.get_dashboard(db, "no-area")
        assert result.today.sessions == 0
        assert result.today.satisfaction == 0.0
        assert result.today.online_visitors == 0
        assert result.trend == []


class TestGetSentimentTrendDefault:
    @pytest.mark.asyncio
    async def test_default_window_uses_seeded_stats(self, db, seeded_interactions):
        result = await analytics_service.get_sentiment_trend_default(db, "as-area")
        assert len(result.trend) == 1
        item = result.trend[0]
        assert item.positive == 1
        assert item.negative == 1
        # neutral = total_messages - positive - negative = 3 - 1 - 1 = 1
        assert item.neutral == 1

    @pytest.mark.asyncio
    async def test_no_stats_returns_empty(self, db):
        result = await analytics_service.get_sentiment_trend_default(db, "no-area")
        assert result.trend == []


class TestGetSentimentTrendExplicitRange:
    @pytest.mark.asyncio
    async def test_explicit_range(self, db, seeded_interactions):
        today = date.today()
        result = await analytics_service.get_sentiment_trend(
            db, "as-area", today.isoformat(), today.isoformat()
        )
        assert len(result.trend) == 1


class TestGetKeywordsReport:
    @pytest.mark.asyncio
    async def test_aggregates_keywords_across_days(self, db):
        area = ScenicArea(id="kw-area", name="关键词测试景区")
        db.add(area)
        await db.flush()

        today = date.today()
        yesterday = today - timedelta(days=1)
        import json
        db.add(DailyStat(
            id="kw-1", scenic_area_id="kw-area", date=today,
            total_sessions=1, total_messages=2,
            positive_count=1, negative_count=1,
            top_keywords=json.dumps([{"word": "大佛", "count": 10}]),
        ))
        db.add(DailyStat(
            id="kw-2", scenic_area_id="kw-area", date=yesterday,
            total_sessions=1, total_messages=2,
            positive_count=1, negative_count=1,
            top_keywords=json.dumps([{"word": "大佛", "count": 3}, {"word": "壮观", "count": 5}]),
        ))
        await db.commit()

        result = await analytics_service.get_keywords_report(db, "kw-area")
        word_map = {k.word: k.count for k in result.keywords}
        assert word_map["大佛"] == 13
        assert word_map["壮观"] == 5

    @pytest.mark.asyncio
    async def test_no_stats_returns_empty(self, db):
        result = await analytics_service.get_keywords_report(db, "no-area")
        assert result.keywords == []


class TestAnalyticsServiceHasNoAggregation:
    def test_run_daily_aggregation_removed(self):
        """run_daily_aggregation 已删除，日报聚合唯一实现迁移到 daily_aggregation 模块。"""
        assert not hasattr(analytics_service, "run_daily_aggregation")
        assert not hasattr(analytics_service, "_extract_keywords")
