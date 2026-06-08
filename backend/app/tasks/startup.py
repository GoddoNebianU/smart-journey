from loguru import logger

from app.database import init_db


async def startup():
    await init_db()
    logger.info("Database initialized")

    try:
        from app.services.rag_service import build_index
        await build_index()
        logger.info("RAG index built")
    except Exception as e:
        logger.warning(f"RAG index build failed: {e}")

    logger.info("Startup complete")


def shutdown():
    logger.info("Shutdown")
