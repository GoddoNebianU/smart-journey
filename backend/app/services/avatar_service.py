from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AvatarConfig

# 形象数据目录：backend/data/avatars/{avatar_id}/
_AVATARS_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "avatars"


async def load_avatar_config(
    db: AsyncSession, scenic_area_id: str
) -> AvatarConfig | None:
    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,  # noqa: E712
    ).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


def list_avatars() -> list[dict]:
    if not _AVATARS_DIR.exists():
        return []
    result: list[dict] = []
    for d in sorted(_AVATARS_DIR.iterdir()):
        if not d.is_dir():
            continue
        if not (d / "net_encode.pt").exists():
            continue
        name = d.name.replace("-", " ").replace("_", " ").title()
        meta_file = d / "avatar_meta.json"
        if meta_file.exists():
            try:
                name = json.loads(meta_file.read_text(encoding="utf-8")).get("name", name)
            except (json.JSONDecodeError, OSError):
                pass
        result.append({"avatar_id": d.name, "name": name})
    return result
