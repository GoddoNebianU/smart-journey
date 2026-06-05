from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import InteractionLog


class InteractionRepository:
    @staticmethod
    async def log_interaction(
        session: AsyncSession,
        session_id: str,
        text: str,
        input_type: str,
        context: list[dict],
    ) -> None:
        log = InteractionLog(
            session_id=session_id,
            input_type=input_type,
            input_text=text,
            knowledge_ids=[c.get("id") for c in context if "id" in c],
        )
        session.add(log)
        await session.commit()

    @staticmethod
    async def count_today_interactions(session: AsyncSession) -> int:
        today = date.today()
        today_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        stmt = select(func.count(InteractionLog.id)).where(
            InteractionLog.created_at >= today_start
        )
        result = await session.execute(stmt)
        return result.scalar() or 0

    @staticmethod
    async def count_today_unique_sessions(session: AsyncSession) -> int:
        today = date.today()
        today_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        stmt = select(func.count(InteractionLog.session_id.distinct())).where(
            InteractionLog.created_at >= today_start
        )
        result = await session.execute(stmt)
        return result.scalar() or 0

    @staticmethod
    async def get_avg_satisfaction(session: AsyncSession) -> float:
        today = date.today()
        today_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        stmt = select(func.avg(InteractionLog.satisfaction)).where(
            InteractionLog.created_at >= today_start,
            InteractionLog.satisfaction.is_not(None),
        )
        result = await session.execute(stmt)
        return float(result.scalar() or 0.0)

    @staticmethod
    async def get_avg_response_time(session: AsyncSession) -> float:
        today = date.today()
        today_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        stmt = select(func.avg(InteractionLog.response_ms)).where(
            InteractionLog.created_at >= today_start,
            InteractionLog.response_ms.is_not(None),
        )
        result = await session.execute(stmt)
        return float(result.scalar() or 0.0)

    @staticmethod
    async def get_hot_questions(session: AsyncSession, limit: int = 10) -> list[dict]:
        stmt = (
            select(
                InteractionLog.input_text,
                func.count(InteractionLog.id).label("cnt"),
            )
            .where(InteractionLog.input_text.is_not(None))
            .group_by(InteractionLog.input_text)
            .order_by(func.count(InteractionLog.id).desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        return [{"question": row.input_text, "count": row.cnt} for row in result.all()]

    @staticmethod
    async def get_sentiment_trend(session: AsyncSession, days: int = 7) -> list[dict]:
        start = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = select(
            func.date_trunc("day", InteractionLog.created_at).label("day"),
            InteractionLog.sentiment_score,
        ).where(
            InteractionLog.created_at >= start,
            InteractionLog.sentiment_score.is_not(None),
        )
        result = await session.execute(stmt)
        rows = result.all()

        buckets: dict[str, dict] = {}
        for row in rows:
            day_key = row.day.isoformat()[:10]
            if day_key not in buckets:
                buckets[day_key] = {"positive": 0, "neutral": 0, "negative": 0}
            score = row.sentiment_score
            if score >= 0.6:
                buckets[day_key]["positive"] += 1
            elif score >= 0.4:
                buckets[day_key]["neutral"] += 1
            else:
                buckets[day_key]["negative"] += 1

        return [{"date": d, **counts} for d, counts in sorted(buckets.items())]
