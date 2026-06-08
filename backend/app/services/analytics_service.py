from __future__ import annotations

import json
import logging
import uuid
from collections import Counter
from datetime import date, datetime, timedelta

import httpx
import jieba
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session
from app.models import DailyStat, InteractionLog, Session
from app.schemas.report import (
    DashboardResponse,
    KeywordItem,
    SentimentResponse,
    SentimentTrendItem,
    TrendItem,
)

logger = logging.getLogger(__name__)

_STOPWORDS = set("的了是在我有个人这那他她它们来去到说着会和就都而但被把让".split())


def _extract_keywords(texts: list[str], top_n: int = 10) -> list[KeywordItem]:
    counter: Counter[str] = Counter()
    for text in texts:
        words = jieba.lcut(text)
        for w in words:
            if len(w) >= 2 and w not in _STOPWORDS:
                counter[w] += 1
    return [KeywordItem(word=w, count=c) for w, c in counter.most_common(top_n)]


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
            "total_sessions": 0,
            "total_messages": 0,
            "positive_count": 0,
            "negative_count": 0,
            "satisfaction": 0.0,
        }
    else:
        total = today_stat.positive_count + today_stat.negative_count
        satisfaction = (
            today_stat.positive_count / total * 100 if total > 0 else 0.0
        )
        today_data = {
            "total_sessions": today_stat.total_sessions,
            "total_messages": today_stat.total_messages,
            "positive_count": today_stat.positive_count,
            "negative_count": today_stat.negative_count,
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


async def run_daily_aggregation(target_date: date | None = None) -> None:
    if target_date is None:
        target_date = date.today() - timedelta(days=1)

    async with async_session() as db:
        stmt = select(Session).where(
            func.date(Session.started_at) == target_date
        )
        result = await db.execute(stmt)
        sessions = result.scalars().all()

        scenic_area_ids = set(s.scenic_area_id for s in sessions)
        for area_id in scenic_area_ids:
            session_ids = [s.id for s in sessions if s.scenic_area_id == area_id]

            session_count = len(session_ids)

            msg_stmt = select(InteractionLog).where(
                InteractionLog.session_id.in_(session_ids)
            )
            msg_result = await db.execute(msg_stmt)
            messages = msg_result.scalars().all()

            total_messages = len(messages)
            positive_count = sum(1 for m in messages if m.sentiment == "positive")
            negative_count = sum(1 for m in messages if m.sentiment == "negative")

            user_messages = [m.content for m in messages if m.role == "user"]
            keywords = _extract_keywords(user_messages, top_n=10)
            top_keywords = json.dumps([k.model_dump() for k in keywords], ensure_ascii=False)

            stat_stmt = select(DailyStat).where(
                DailyStat.scenic_area_id == area_id,
                DailyStat.date == target_date,
            )
            stat_result = await db.execute(stat_stmt)
            stat = stat_result.scalar_one_or_none()

            if stat is None:
                stat = DailyStat(
                    id=str(uuid.uuid4()),
                    scenic_area_id=area_id,
                    date=target_date,
                    total_sessions=session_count,
                    total_messages=total_messages,
                    positive_count=positive_count,
                    negative_count=negative_count,
                    top_keywords=top_keywords,
                )
                db.add(stat)
            else:
                stat.total_sessions = session_count
                stat.total_messages = total_messages
                stat.positive_count = positive_count
                stat.negative_count = negative_count
                stat.top_keywords = top_keywords

            await db.commit()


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
