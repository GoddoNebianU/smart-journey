from __future__ import annotations

import json
import logging
from datetime import date, timedelta

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import DailyStat
from app.schemas.report import (
    DashboardResponse,
    SentimentResponse,
    SentimentTrendItem,
    TrendItem,
)

logger = logging.getLogger(__name__)


async def get_dashboard(db: AsyncSession, scenic_area_id: str) -> DashboardResponse:
    today = date.today()

    stmt = select(DailyStat).where(
        DailyStat.scenic_area_id == scenic_area_id,
        DailyStat.date == today,
    )
    result = await db.execute(stmt)
    today_stat = result.scalar_one_or_none()

    if today_stat is None:
        today_data = {
            "sessions": 0,
            "online_visitors": 0,
            "satisfaction": 0.0,
        }
    else:
        total = today_stat.positive_count + today_stat.negative_count
        satisfaction = (
            today_stat.positive_count / total * 100 if total > 0 else 0.0
        )
        today_data = {
            "sessions": today_stat.total_sessions,
            "online_visitors": 0,
            "satisfaction": round(satisfaction, 1),
        }

    start = today - timedelta(days=6)
    trend_stmt = (
        select(DailyStat)
        .where(
            DailyStat.scenic_area_id == scenic_area_id,
            DailyStat.date >= start,
            DailyStat.date <= today,
        )
        .order_by(DailyStat.date.asc())
    )
    trend_result = await db.execute(trend_stmt)
    stats = trend_result.scalars().all()

    trend_map = {s.date: s for s in stats}
    trend: list[TrendItem] = []
    for i in range(7):
        d = start + timedelta(days=i)
        s = trend_map.get(d)
        if s:
            total = s.positive_count + s.negative_count
            sat = s.positive_count / total * 100 if total > 0 else 0.0
            trend.append(TrendItem(date=d.isoformat(), satisfaction=round(sat, 1), sessions=s.total_sessions))
        else:
            trend.append(TrendItem(date=d.isoformat(), satisfaction=0.0, sessions=0))

    return DashboardResponse(today=today_data, trend=trend)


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

    items = []
    for s in stats:
        neutral = s.total_messages - s.positive_count - s.negative_count
        items.append(
            SentimentTrendItem(
                date=s.date.isoformat(),
                positive=s.positive_count,
                neutral=max(neutral, 0),
                negative=s.negative_count,
            )
        )

    return SentimentResponse(trend=items)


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
