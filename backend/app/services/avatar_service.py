from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AvatarConfig


async def load_avatar_config(
    db: AsyncSession, scenic_area_id: str
) -> AvatarConfig | None:
    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,
    ).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
