from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.utils.logging import logger

engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
logger.info(f"Database engine created: {settings.DATABASE_URL}")


async def get_db() -> AsyncSession:
    async with async_session_factory() as session:
        yield session
