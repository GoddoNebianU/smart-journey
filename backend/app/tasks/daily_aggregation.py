from apscheduler.schedulers.asyncio import AsyncIOScheduler
from loguru import logger

from app.database import async_session
from app.models.daily_stat import DailyStat
from app.models.interaction_log import InteractionLog
from app.models.session import Session

scheduler = AsyncIOScheduler()


async def aggregate_daily_stats():
    from datetime import date

    import jieba
    from sqlalchemy import func, select

    yesterday = date.today()
    async with async_session() as db:
        result = await db.execute(
            select(
                InteractionLog.session_id,
                func.count(InteractionLog.id),
            ).where(
                InteractionLog.role == "user",
                func.date(InteractionLog.created_at) == yesterday,
            )
        )

        sentiment_result = await db.execute(
            select(
                InteractionLog.sentiment,
                func.count(InteractionLog.id),
            ).where(
                func.date(InteractionLog.created_at) == yesterday,
            )
        )
        sentiments = {row[0]: row[1] for row in sentiment_result}

        messages = await db.execute(
            select(InteractionLog.content)
            .where(
                InteractionLog.role == "user",
                func.date(InteractionLog.created_at) == yesterday,
            )
        )
        word_freq: dict[str, int] = {}
        for (content,) in messages:
            if not content:
                continue
            tokens = [t for t in jieba.lcut(content) if len(t) >= 2]
            for t in tokens:
                word_freq[t] = word_freq.get(t, 0) + 1

        top_keywords = sorted(word_freq.items(), key=lambda x: -x[1])[:20]

        session_count = await db.execute(
            select(func.count(Session.id)).where(
                func.date(Session.started_at) == yesterday,
            )
        )

        from app.config import settings
        import uuid

        stat = DailyStat(
            id=str(uuid.uuid4()),
            scenic_area_id=settings.scenic_area_id,
            date=yesterday,
            total_sessions=session_count.scalar() or 0,
            total_messages=sum(row[1] for row in result),
            positive_count=sentiments.get("positive", 0),
            negative_count=sentiments.get("negative", 0),
            top_keywords=[{"word": w, "count": c} for w, c in top_keywords],
        )
        db.add(stat)
        await db.commit()

    logger.info(f"Daily stats aggregated for {yesterday}")


def start_scheduler():
    scheduler.add_job(aggregate_daily_stats, "cron", hour=0, minute=5)
    scheduler.start()
    logger.info("Scheduler started")
