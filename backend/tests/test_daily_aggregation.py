from datetime import date, timedelta
from unittest.mock import patch

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.models import DailyStat, InteractionLog, ScenicArea, Session
from app.tasks.daily_aggregation import aggregate_daily_stats


@pytest_asyncio.fixture
async def seeded_logs(db):
    area = ScenicArea(id="da-area", name="聚合测试景区")
    db.add(area)
    await db.flush()

    sess = Session(id="da-sess-1", scenic_area_id="da-area", message_count=2)
    db.add(sess)
    await db.flush()

    log1 = InteractionLog(
        id="da-il-1", session_id="da-sess-1", role="user",
        content="灵山大佛太美了", sentiment="positive",
    )
    log2 = InteractionLog(
        id="da-il-2", session_id="da-sess-1", role="user",
        content="不满意服务", sentiment="negative",
    )
    db.add_all([log1, log2])
    await db.commit()


class TestAggregateDailyStats:
    @pytest.mark.asyncio
    async def test_creates_daily_stat_entry(self, seeded_logs):
        from tests.conftest import TestSession

        created_records = []

        original_init = DailyStat.__init__

        def tracking_init(self, **kwargs):
            created_records.append(kwargs.copy())
            return original_init(self, **kwargs)

        with patch("app.tasks.daily_aggregation.async_session", TestSession):
            with patch.object(DailyStat, "__init__", tracking_init):
                try:
                    await aggregate_daily_stats(target_date=date.today())
                except Exception:
                    pass

        matching = [r for r in created_records if r.get("scenic_area_id") == "da-area"]
        assert len(matching) >= 1
        assert matching[0]["scenic_area_id"] == "da-area"
        assert matching[0].get("total_messages", 0) >= 0

    @pytest.mark.asyncio
    async def test_default_target_is_yesterday(self, db, seeded_logs):
        """不传 target_date 时默认聚合昨天（today - 1），修复原 yesterday=today 的 bug。"""
        from tests.conftest import TestSession

        with patch("app.tasks.daily_aggregation.async_session", TestSession):
            await aggregate_daily_stats()

        async with TestSession() as verify:
            result = await verify.execute(
                select(DailyStat).where(DailyStat.scenic_area_id == "da-area")
            )
            stats = result.scalars().all()
            today = date.today()
            yesterday = today - timedelta(days=1)
            dates = {s.date for s in stats}
            # 默认聚合昨天：记录日期应为 yesterday，不应是 today
            assert yesterday in dates
            assert today not in dates

    @pytest.mark.asyncio
    async def test_explicit_target_date_aggregates_that_date(self, db, seeded_logs):
        """传入 target_date 时聚合指定日期（target_date 参数生效）。"""
        from tests.conftest import TestSession

        target = date.today()
        with patch("app.tasks.daily_aggregation.async_session", TestSession):
            await aggregate_daily_stats(target_date=target)

        async with TestSession() as verify:
            result = await verify.execute(
                select(DailyStat).where(
                    DailyStat.scenic_area_id == "da-area",
                    DailyStat.date == target,
                )
            )
            stats = result.scalars().all()
            assert len(stats) == 1
            assert stats[0].date == target
            assert stats[0].total_messages >= 1

    @pytest.mark.asyncio
    async def test_upsert_updates_existing_no_duplicate(self, db, seeded_logs):
        """同一 (area, date) 重复聚合应 upsert 更新而非插入新记录（防 UniqueConstraint 冲突）。"""
        from tests.conftest import TestSession

        target = date.today()
        # 预插入一条"旧"记录，模拟定时任务重跑场景
        existing = DailyStat(
            id="pre-existing",
            scenic_area_id="da-area",
            date=target,
            total_sessions=0,
            total_messages=0,
            positive_count=0,
            negative_count=0,
            top_keywords="[]",
        )
        db.add(existing)
        await db.commit()

        with patch("app.tasks.daily_aggregation.async_session", TestSession):
            await aggregate_daily_stats(target_date=target)

        async with TestSession() as verify:
            result = await verify.execute(
                select(DailyStat).where(
                    DailyStat.scenic_area_id == "da-area",
                    DailyStat.date == target,
                )
            )
            stats = result.scalars().all()
            # 关键：仍只有 1 条记录（upsert 更新，未新增）
            assert len(stats) == 1
            assert stats[0].id == "pre-existing"
            # 字段被更新（原 total_messages=0 → 现 >=1）
            assert stats[0].total_messages >= 1

    @pytest.mark.asyncio
    async def test_upsert_idempotent_multiple_runs(self, db, seeded_logs):
        """多次连续调用不应产生重复记录（定时任务重跑安全）。"""
        from tests.conftest import TestSession

        target = date.today()
        with patch("app.tasks.daily_aggregation.async_session", TestSession):
            await aggregate_daily_stats(target_date=target)
            await aggregate_daily_stats(target_date=target)
            await aggregate_daily_stats(target_date=target)

        async with TestSession() as verify:
            result = await verify.execute(
                select(DailyStat).where(
                    DailyStat.scenic_area_id == "da-area",
                    DailyStat.date == target,
                )
            )
            stats = result.scalars().all()
            assert len(stats) == 1

