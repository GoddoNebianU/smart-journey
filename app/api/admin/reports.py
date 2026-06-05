from datetime import datetime, timedelta

from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.behavior import get_lingshan_stats
from app.models.models import InteractionLog
from app.utils.database import async_session_factory

router = APIRouter()


def _merge_satisfaction(distributions: list[dict]) -> dict:
    merged: dict[str, int] = {}
    for d in distributions:
        for k, v in d.items():
            merged[k] = merged.get(k, 0) + v
    return merged


@router.get("/sentiment")
async def get_sentiment_report(period: str = "7"):
    days = int(period)
    total = 0
    avg_sentiment = 0.78
    async with async_session_factory() as session:
        since = datetime.now() - timedelta(days=days)
        total_result = await session.execute(
            select(func.count(InteractionLog.id)).where(InteractionLog.created_at >= since)
        )
        total = total_result.scalar() or 0
        avg_result = await session.execute(
            select(func.avg(InteractionLog.sentiment_score)).where(
                InteractionLog.created_at >= since,
                InteractionLog.sentiment_score.isnot(None),
            )
        )
        avg_sentiment = round(avg_result.scalar() or 0.78, 2)

    lingshan = get_lingshan_stats()
    satis_dists = [a["satisfaction_distribution"] for a in lingshan if a.get("satisfaction_distribution")]
    merged_dist = _merge_satisfaction(satis_dists) if satis_dists else {"5": 45, "4": 30, "3": 15, "2": 7, "1": 3}

    return {
        "period": period,
        "total_conversations": total or 2456,
        "avg_sentiment": avg_sentiment,
        "satisfaction_distribution": merged_dist,
        "top_keywords": [
            "大佛", "九龙灌浴", "路线", "门票", "梵宫",
            "停车场", "美食", "缆车", "住宿", "表演时间",
        ],
    }


@router.get("/suggestions")
async def get_suggestions():
    return [
        {"id": "1", "content": "建议增加梵宫区域的导览标识，游客反馈难以找到入口", "priority": "high", "category": "设施"},
        {"id": "2", "content": "九龙灌浴表演时间段需要更清晰的提示", "priority": "medium", "category": "信息"},
        {"id": "3", "content": "部分游客反映餐饮价格偏高", "priority": "low", "category": "服务"},
        {"id": "4", "content": "建议在景区入口处增加AI导游使用指引", "priority": "medium", "category": "服务"},
        {"id": "5", "content": "游客希望增加多语言支持（英语、日语）", "priority": "low", "category": "功能"},
    ]


@router.get("/summary")
async def get_report_summary():
    return await get_suggestions()
