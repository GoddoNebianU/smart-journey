from datetime import date, timedelta

from fastapi import APIRouter, Depends

from app.api.deps import get_dashboard_service
from app.core.behavior import get_lingshan_stats, get_top_attractions, load_behavior_stats
from app.services.dashboard_service import DashboardService

router = APIRouter()

_FALLBACK_HOT_QUESTIONS = [
    {"question": "灵山大佛多高？", "count": 156},
    {"question": "门票多少钱？", "count": 142},
    {"question": "推荐路线", "count": 128},
    {"question": "九龙灌浴几点开始？", "count": 115},
    {"question": "梵宫开放时间", "count": 98},
    {"question": "停车场在哪？", "count": 87},
    {"question": "有缆车吗？", "count": 76},
    {"question": "附近有什么好吃的", "count": 65},
    {"question": "五印坛城介绍", "count": 54},
    {"question": "残疾人可以游览吗", "count": 43},
]


@router.get("/stats")
async def get_stats(
    service: DashboardService = Depends(get_dashboard_service),
):
    db_stats = await service.get_stats()
    behavior = load_behavior_stats()
    lingshan = get_lingshan_stats()
    total_visitors = sum(a["visitor_count"] for a in lingshan)
    avg_stay = round(sum(a["avg_stay_hours"] * a["visitor_count"] for a in lingshan) / max(total_visitors, 1), 2)
    avg_satisfaction = round(sum(a["avg_satisfaction"] * a["visitor_count"] for a in lingshan) / max(total_visitors, 1), 2)
    db_stats.update({
        "behavior_total_visitors": total_visitors,
        "behavior_avg_stay_hours": avg_stay,
        "behavior_avg_satisfaction": avg_satisfaction,
        "behavior_unique_tourists": behavior["unique_tourists"],
    })
    return db_stats


@router.get("/hot-questions")
async def get_hot_questions(
    limit: int = 10,
    service: DashboardService = Depends(get_dashboard_service),
):
    result = await service.get_hot_questions(limit=limit)
    if not result:
        return _FALLBACK_HOT_QUESTIONS
    return result


@router.get("/sentiment-trend")
async def get_sentiment_trend(
    days: int = 7,
    service: DashboardService = Depends(get_dashboard_service),
):
    result = await service.get_sentiment_trend(days=days)
    if not result:
        base = date.today() - timedelta(days=6)
        return [
            {
                "date": (base + timedelta(days=i)).strftime("%m-%d"),
                "positive": 65 + i * 2,
                "neutral": 25 - i,
                "negative": 10 - i,
            }
            for i in range(7)
        ]
    return result


@router.get("/attraction-stats")
async def get_attraction_stats():
    return get_lingshan_stats()


@router.get("/top-attractions")
async def get_top_attractions_endpoint(limit: int = 10):
    return get_top_attractions(limit=limit)
