from __future__ import annotations

import asyncio
import logging
from collections import deque
from collections.abc import AsyncIterator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.avatar.engine import AvatarEngine, MockAvatarEngine
from app.models import AvatarConfig

logger = logging.getLogger(__name__)

PRE_BUFFER = 5
MAX_QUEUE = 30
JPEG_QUALITY = 85

_engine: MockAvatarEngine | AvatarEngine | None = None


def get_engine() -> MockAvatarEngine | AvatarEngine:
    global _engine
    if _engine is None:
        _engine = MockAvatarEngine()
    return _engine


def set_engine(engine: MockAvatarEngine | AvatarEngine) -> None:
    global _engine
    _engine = engine


async def load_avatar_config(
    db: AsyncSession, scenic_area_id: str
) -> AvatarConfig | None:
    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,
    ).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def generate_frames(
    audio_data: bytes,
    avatar_image_path: str,
    fps: int = 25,
) -> AsyncIterator[bytes]:
    engine = get_engine()
    buffer: deque[bytes] = deque()
    frame_count = 0

    try:
        frame_gen = engine.generate_frames(avatar_image_path, audio_data, fps=fps)
        if asyncio.iscoroutine(frame_gen):
            frame_gen = await frame_gen
        async for frame in frame_gen:
            buffer.append(frame)
            frame_count += 1

            if len(buffer) >= PRE_BUFFER:
                yield buffer.popleft()

            while len(buffer) > MAX_QUEUE:
                buffer.popleft()

        while buffer:
            yield buffer.popleft()

    except Exception:
        logger.exception("Avatar frame generation failed")
        if buffer:
            while buffer:
                yield buffer.popleft()
        return


async def generate_frames_graceful(
    audio_data: bytes,
    avatar_image_path: str,
    fps: int = 25,
) -> AsyncIterator[bytes]:
    try:
        async for frame in generate_frames(audio_data, avatar_image_path, fps):
            yield frame
    except Exception:
        logger.warning("Avatar engine unavailable, skipping video frames")
        return
