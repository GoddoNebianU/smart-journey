from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

DATABASE_URL = f"sqlite+aiosqlite:///{settings.data_dir}/smart_journey.db"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """获取数据库会话（依赖注入用）。"""
    async with async_session() as session:
        yield session


async def init_db() -> None:
    """创建所有表（如不存在）。"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
