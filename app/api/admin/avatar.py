from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.deps import DbSession, get_avatar_engine
from app.core.avatar import AvatarEngine
from app.models.models import DigitalHumanConfig
from app.utils.logging import logger

router = APIRouter()


@router.get("/config")
async def get_avatar_config(session: DbSession):
    result = await session.execute(select(DigitalHumanConfig).limit(1))
    config = result.scalar_one_or_none()
    if config is None:
        return {
            "name": "default",
            "avatar_url": "",
            "voice_id": "zh-CN-XiaoxiaoNeural",
            "voice_config": {"speed": 1.0, "emotion": "gentle"},
            "is_active": False,
        }
    return {
        "name": config.name or "default",
        "avatar_url": config.avatar_url or "",
        "voice_id": config.voice_id or "zh-CN-XiaoxiaoNeural",
        "voice_config": config.voice_config or {"speed": 1.0, "emotion": "gentle"},
        "is_active": config.is_active or False,
    }


@router.put("/config")
async def update_avatar_config(config: dict, session: DbSession):
    result = await session.execute(select(DigitalHumanConfig).limit(1))
    db_config = result.scalar_one_or_none()
    if db_config is None:
        db_config = DigitalHumanConfig(
            name=config.get("name", "default"),
            avatar_url=config.get("avatar_url", ""),
            voice_id=config.get("voice_id", "zh-CN-XiaoxiaoNeural"),
            voice_config=config.get("voice_config", {"speed": 1.0, "emotion": "gentle"}),
            is_active=config.get("is_active", False),
        )
        session.add(db_config)
    else:
        if "name" in config:
            db_config.name = config["name"]
        if "avatar_url" in config:
            db_config.avatar_url = config["avatar_url"]
        if "voice_id" in config:
            db_config.voice_id = config["voice_id"]
        if "voice_config" in config:
            db_config.voice_config = config["voice_config"]
        if "is_active" in config:
            db_config.is_active = config["is_active"]
    await session.commit()
    await session.refresh(db_config)
    logger.info(f"Avatar config updated: voice_id={db_config.voice_id}")
    return {
        "name": db_config.name,
        "avatar_url": db_config.avatar_url,
        "voice_id": db_config.voice_id,
        "voice_config": db_config.voice_config,
        "is_active": db_config.is_active,
    }
