from loguru import logger

from app.database import init_db
from app.tasks.daily_aggregation import aggregate_daily_stats, scheduler


async def startup():
    await init_db()
    logger.info("Database initialized")

    try:
        from app.services.rag_service import build_index
        await build_index()
        logger.info("RAG index built")
    except Exception as e:
        logger.warning(f"RAG index build failed: {e}")

    # 接线定时任务：每日 0:05 聚合昨天数据。replace_existing 保证 startup
    # 重复调用时不会重复注册（幂等，供测试与异常重启使用）
    scheduler.add_job(
        aggregate_daily_stats,
        "cron",
        hour=0,
        minute=5,
        id="daily_aggregation",
        replace_existing=True,
    )
    from app.tasks.media_cleanup import cleanup_media_files

    scheduler.add_job(
        cleanup_media_files,
        "cron",
        hour=2,
        minute=0,
        id="media_cleanup",
        replace_existing=True,
    )
    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler started (daily aggregation @ 00:05, media cleanup @ 02:00)")

    logger.info("Startup complete")


def shutdown():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler shutdown")
    logger.info("Shutdown")
