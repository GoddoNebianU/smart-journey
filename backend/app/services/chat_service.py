from __future__ import annotations

import asyncio
import time
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

from anyio.to_thread import run_sync
from loguru import logger

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models import AvatarConfig, InteractionLog, Session
from app.schemas.chat import (
    ConnectedOut,
    ErrorOut,
    MessageOut,
    PongOut,
    SystemOut,
)
from app.services import rag_service, sentiment_service
from app.services.voice_service import asr

_AUDIO_DIR = Path(__file__).resolve().parent.parent / "audio_files"


def _write_audio_sync(file_path: Path, audio_bytes: bytes) -> None:
    file_path.write_bytes(audio_bytes)


async def create_session(db: AsyncSession, scenic_area_id: str) -> Session:
    session = Session(
        id=str(uuid.uuid4()),
        scenic_area_id=scenic_area_id,
        message_count=0,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    logger.info(f"会话创建: session_id={session.id}, scenic_area_id={scenic_area_id}")
    return session


async def end_session(db: AsyncSession, session_id: str) -> None:
    from datetime import datetime, timezone

    started_at = None
    from sqlalchemy import select
    result = await db.execute(select(Session.started_at).where(Session.id == session_id))
    row = result.one_or_none()
    if row:
        started_at = row[0]

    stmt = (
        update(Session)
        .where(Session.id == session_id)
        .values(ended_at=datetime.now(timezone.utc))
    )
    await db.execute(stmt)
    await db.commit()

    if started_at:
        if started_at.tzinfo is None:
            duration = (datetime.now() - started_at).total_seconds()
        else:
            duration = (datetime.now(timezone.utc) - started_at).total_seconds()
        logger.info(f"会话结束: session_id={session_id}, 持续时长={duration:.1f}s")
    else:
        logger.info(f"会话结束: session_id={session_id}")


async def _save_message(
    db: AsyncSession, session_id: str, role: str, content: str, msg_type: str | None = None
) -> InteractionLog:
    log = InteractionLog(
        id=str(uuid.uuid4()),
        session_id=session_id,
        role=role,
        content=content,
        msg_type=msg_type,
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


async def _increment_message_count(db: AsyncSession, session_id: str) -> None:
    stmt = (
        update(Session)
        .where(Session.id == session_id)
        .values(message_count=Session.message_count + 1)
    )
    await db.execute(stmt)
    await db.commit()


def get_capabilities() -> dict:
    return {
        "asr_available": True,
        "tts_available": True,
        "avatar_active": True,
    }


async def _get_avatar_config(scenic_area_id: str) -> AvatarConfig | None:
    async with async_session() as db:
        from app.services.avatar_service import load_avatar_config
        return await load_avatar_config(db, scenic_area_id)


async def _render_avatar_video(
    audio_bytes: bytes, avatar_config: AvatarConfig | None, filename: str
) -> str | None:
    from app.core.avatar.renderer import get_avatar_renderer

    renderer = get_avatar_renderer()
    avatar_id = (
        avatar_config.avatar_id
        if avatar_config and avatar_config.avatar_id
        else "female-guide"
    )
    video_filename = await renderer.render(audio_bytes, avatar_id, filename)
    if video_filename:
        return f"/api/video/{video_filename}"
    return None


async def handle_text_input(
    session_id: str,
    text: str,
    scenic_area_id: str,
) -> AsyncIterator[dict]:
    async with async_session() as db:
        await _save_message(db, session_id, "user", text, "text")
        await _increment_message_count(db, session_id)

    avatar_config = await _get_avatar_config(scenic_area_id)
    voice = avatar_config.voice_id if avatar_config and avatar_config.voice_id else "Cherry"
    speed = avatar_config.voice_speed if avatar_config else 1.0

    t0 = time.time()
    full_text = ""

    text_stream = rag_service.query(text, scenic_area_id=scenic_area_id)
    async for token in text_stream:
        full_text += token

    audio_url: str | None = None
    video_url: str | None = None

    try:
        from app.core.voice.tts_client import TTSClient
        from app.config import settings
        tts = TTSClient(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
            model=settings.tts_model,
        )

        audio_chunks: list[bytes] = []
        async for chunk in tts.synthesize(full_text, voice=voice, speed=speed):
            audio_chunks.append(chunk)

        if audio_chunks:
            audio_bytes = b"".join(audio_chunks)
            file_uuid = uuid.uuid4()
            filename = f"{file_uuid}.wav"

            _AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            file_path = _AUDIO_DIR / filename
            await run_sync(_write_audio_sync, file_path, audio_bytes)

            audio_url = f"/api/audio/{filename}"
            logger.info(f"TTS 合成成功: 音频大小={len(audio_bytes)} 字节, file={filename}")

            video_url = await _render_avatar_video(audio_bytes, avatar_config, filename)
    except Exception:
        logger.error(f"TTS 合成失败: text='{full_text[:50]}'")

    yield MessageOut(full_text=full_text, audio_url=audio_url, video_url=video_url).model_dump()
    elapsed = time.time() - t0
    logger.info(f"文本消息处理耗时: session_id={session_id}, 耗时={elapsed:.3f}s, 文本长度={len(full_text)}")

    async with async_session() as db:
        await _save_message(db, session_id, "assistant", full_text, "text")
        await _increment_message_count(db, session_id)

        logs_stmt = select(InteractionLog).where(
            InteractionLog.session_id == session_id,
            InteractionLog.role == "user",
        ).order_by(InteractionLog.created_at.desc()).limit(1)
        result = await db.execute(logs_stmt)
        last_user_log = result.scalar_one_or_none()
        if last_user_log and last_user_log.sentiment is None:
            sentiment_service.fire_and_forget(last_user_log.id, last_user_log.content)


async def handle_audio_input(
    session_id: str,
    audio_data: bytes,
    scenic_area_id: str,
) -> AsyncIterator[dict]:
    text = await asr(audio_data)
    if not text:
        yield ErrorOut(code="asr_failed", message="语音识别暂时不可用，请使用文字输入").model_dump()
        return

    yield SystemOut(message=f"语音识别结果：{text}").model_dump()

    async for msg in handle_text_input(session_id, text, scenic_area_id):
        yield msg
