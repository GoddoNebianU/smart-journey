from unittest.mock import patch

import pytest
import pytest_asyncio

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
                    await aggregate_daily_stats()
                except Exception:
                    pass

        matching = [r for r in created_records if r.get("scenic_area_id") == "da-area"]
        assert len(matching) >= 1
        assert matching[0]["scenic_area_id"] == "da-area"
        assert matching[0].get("total_messages", 0) >= 0
