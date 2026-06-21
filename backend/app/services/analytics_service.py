from __future__ import annotations

import json
import logging
from datetime import date, timedelta

import httpx
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import DailyStat, Session
from app.schemas.report import (
    DashboardResponse,
    DashboardToday,
    KeywordItem,
    KeywordsResponse,
    SentimentResponse,
    SentimentTrendItem,
    TrendItem,
)

logger = logging.getLogger(__name__)

TREND_WINDOW_DAYS = 30


def compute_satisfaction(positive: int, negative: int) -> float:
    """满意率 = 正向反馈占比（0-1），无反馈时返回 0.0。"""
    total = positive + negative
    if total <= 0:
        return 0.0
    return round(positive / total, 2)


def _parse_keywords(raw: str | None) -> list[KeywordItem]:
    if not raw:
        return []
    return [KeywordItem(**kw) for kw in json.loads(raw)]


async def get_today_sessions(db: AsyncSession, scenic_area_id: str) -> int:
    today = date.today()
    stmt = select(func.count()).select_from(Session).where(
        Session.scenic_area_id == scenic_area_id,
        func.date(Session.started_at) == today,
    )
    result = await db.execute(stmt)
    return result.scalar() or 0


async def get_online_visitors(db: AsyncSession, scenic_area_id: str) -> int:
    stmt = select(func.count()).select_from(Session).where(
        Session.scenic_area_id == scenic_area_id,
        Session.ended_at.is_(None),
    )
    result = await db.execute(stmt)
    return result.scalar() or 0


async def _recent_stats(
    db: AsyncSession, scenic_area_id: str, days: int = TREND_WINDOW_DAYS
) -> list[DailyStat]:
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    stmt = (
        select(DailyStat)
        .where(
            DailyStat.scenic_area_id == scenic_area_id,
            DailyStat.date >= start_date,
            DailyStat.date <= end_date,
        )
        .order_by(DailyStat.date.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_dashboard(db: AsyncSession, scenic_area_id: str) -> DashboardResponse:
    today = date.today()

    today_sessions = await get_today_sessions(db, scenic_area_id)
    online_visitors = await get_online_visitors(db, scenic_area_id)

    stat_stmt = select(DailyStat).where(
        DailyStat.scenic_area_id == scenic_area_id,
        DailyStat.date == today,
    )
    stat_result = await db.execute(stat_stmt)
    today_stat = stat_result.scalar_one_or_none()

    satisfaction = 0.0
    top_keywords: list[KeywordItem] = []
    if today_stat is not None:
        satisfaction = compute_satisfaction(today_stat.positive_count, today_stat.negative_count)
        top_keywords = _parse_keywords(today_stat.top_keywords)

    trend_stats = await _recent_stats(db, scenic_area_id, TREND_WINDOW_DAYS)
    trend_items = [
        TrendItem(
            date=s.date.isoformat(),
            sessions=s.total_sessions,
            satisfaction=compute_satisfaction(s.positive_count, s.negative_count),
        )
        for s in trend_stats
    ]

    return DashboardResponse(
        today=DashboardToday(
            sessions=today_sessions,
            online_visitors=online_visitors,
            satisfaction=satisfaction,
            top_keywords=top_keywords,
        ),
        trend=trend_items,
    )


async def get_sentiment_trend(
    db: AsyncSession, scenic_area_id: str, start_date: str, end_date: str
) -> SentimentResponse:
    stmt = (
        select(DailyStat)
        .where(
            DailyStat.scenic_area_id == scenic_area_id,
            DailyStat.date >= start_date,
            DailyStat.date <= end_date,
        )
        .order_by(DailyStat.date.asc())
    )
    result = await db.execute(stmt)
    stats = result.scalars().all()

    items = [
        SentimentTrendItem(
            date=s.date.isoformat(),
            positive=s.positive_count,
            neutral=max(s.total_messages - s.positive_count - s.negative_count, 0),
            negative=s.negative_count,
        )
        for s in stats
    ]

    return SentimentResponse(trend=items)


async def get_sentiment_trend_default(
    db: AsyncSession, scenic_area_id: str
) -> SentimentResponse:
    """默认窗口：今日往前 30 天。"""
    end_date = date.today()
    start_date = end_date - timedelta(days=TREND_WINDOW_DAYS - 1)
    return await get_sentiment_trend(
        db, scenic_area_id, start_date.isoformat(), end_date.isoformat()
    )


async def get_keywords_report(
    db: AsyncSession, scenic_area_id: str
) -> KeywordsResponse:
    stats = await _recent_stats(db, scenic_area_id, TREND_WINDOW_DAYS)

    word_counts: dict[str, int] = {}
    for s in stats:
        for kw in _parse_keywords(s.top_keywords):
            word_counts[kw.word] = word_counts.get(kw.word, 0) + kw.count

    sorted_keywords = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:50]
    return KeywordsResponse(
        keywords=[KeywordItem(word=w, count=c) for w, c in sorted_keywords]
    )


async def generate_report(
    db: AsyncSession, scenic_area_id: str, start_date: str, end_date: str
) -> str:
    stmt = (
        select(DailyStat)
        .where(
            DailyStat.scenic_area_id == scenic_area_id,
            DailyStat.date >= start_date,
            DailyStat.date <= end_date,
        )
        .order_by(DailyStat.date.asc())
    )
    result = await db.execute(stmt)
    stats = result.scalars().all()

    summary = {
        "total_sessions": sum(s.total_sessions for s in stats),
        "total_messages": sum(s.total_messages for s in stats),
        "total_positive": sum(s.positive_count for s in stats),
        "total_negative": sum(s.negative_count for s in stats),
        "days": len(stats),
        "daily_breakdown": [
            {
                "date": s.date.isoformat(),
                "sessions": s.total_sessions,
                "messages": s.total_messages,
                "positive": s.positive_count,
                "negative": s.negative_count,
                "keywords": s.top_keywords,
            }
            for s in stats
        ],
    }

    prompt = (
        "你是一位数据分析助手。请根据以下景区运营数据，用中文生成一份简洁的分析报告和改进建议。\n\n"
        f"数据概要：{json.dumps(summary, ensure_ascii=False, indent=2)}\n\n"
        "请包含：1. 整体趋势分析 2. 游客满意度评价 3. 改进建议（3-5条）"
    )

    url = f"{settings.siliconflow_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.siliconflow_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.llm_model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 2000,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    return data.get("choices", [{}])[0].get("message", {}).get("content", "")
