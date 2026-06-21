import json
import uuid
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from loguru import logger

from app.database import async_session
from app.models.daily_stat import DailyStat
from app.models.interaction_log import InteractionLog
from app.models.session import Session

scheduler = AsyncIOScheduler()


async def aggregate_daily_stats(target_date: date | None = None):
    import jieba
    from sqlalchemy import func, select

    # 变量名与值必须一致：聚合的是"昨天"的数据；允许传入指定日期便于测试/补跑
    yesterday = target_date if target_date is not None else date.today() - timedelta(days=1)
    try:
        async with async_session() as db:
            areas_result = await db.execute(
                select(func.distinct(Session.scenic_area_id))
            )
            area_ids = [row[0] for row in areas_result if row[0] is not None]
            logger.info(f"日报聚合开始: 景区数量={len(area_ids)}, 日期={yesterday}")

            for area_id in area_ids:
                result = await db.execute(
                    select(
                        InteractionLog.session_id,
                        func.count(InteractionLog.id),
                    ).where(
                        InteractionLog.role == "user",
                        func.date(InteractionLog.created_at) == yesterday,
                        InteractionLog.session_id.in_(
                            select(Session.id).where(Session.scenic_area_id == area_id)
                        ),
                    )
                )

                sentiment_result = await db.execute(
                    select(
                        InteractionLog.sentiment,
                        func.count(InteractionLog.id),
                    ).where(
                        func.date(InteractionLog.created_at) == yesterday,
                        InteractionLog.session_id.in_(
                            select(Session.id).where(Session.scenic_area_id == area_id)
                        ),
                    )
                )
                sentiments = {row[0]: row[1] for row in sentiment_result}

                messages = await db.execute(
                    select(InteractionLog.content)
                    .where(
                        InteractionLog.role == "user",
                        func.date(InteractionLog.created_at) == yesterday,
                        InteractionLog.session_id.in_(
                            select(Session.id).where(Session.scenic_area_id == area_id)
                        ),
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
                keywords_json = json.dumps(
                    [{"word": w, "count": c} for w, c in top_keywords], ensure_ascii=False
                )

                session_count = await db.execute(
                    select(func.count(Session.id)).where(
                        Session.scenic_area_id == area_id,
                        func.date(Session.started_at) == yesterday,
                    )
                )
                total_sessions = session_count.scalar() or 0
                total_messages = sum(row[1] for row in result)
                positive_count = sentiments.get("positive", 0)
                negative_count = sentiments.get("negative", 0)

                # upsert：先查 (scenic_area_id, date) 唯一约束是否已有记录，
                # 有则更新，无则插入，避免定时任务重跑时触发 UniqueConstraint 冲突
                existing = await db.execute(
                    select(DailyStat).where(
                        DailyStat.scenic_area_id == area_id,
                        DailyStat.date == yesterday,
                    )
                )
                stat = existing.scalar_one_or_none()
                if stat is None:
                    stat = DailyStat(
                        id=str(uuid.uuid4()),
                        scenic_area_id=area_id,
                        date=yesterday,
                        total_sessions=total_sessions,
                        total_messages=total_messages,
                        positive_count=positive_count,
                        negative_count=negative_count,
                        top_keywords=keywords_json,
                    )
                    db.add(stat)
                else:
                    stat.total_sessions = total_sessions
                    stat.total_messages = total_messages
                    stat.positive_count = positive_count
                    stat.negative_count = negative_count
                    stat.top_keywords = keywords_json

                logger.info(
                    f"景区聚合结果: area_id={area_id}, "
                    f"会话数={total_sessions}, 消息数={total_messages}"
                )
            await db.commit()

        logger.info(f"Daily stats aggregated for {yesterday}")
    except Exception:
        logger.exception(f"日报聚合异常: date={yesterday}")
