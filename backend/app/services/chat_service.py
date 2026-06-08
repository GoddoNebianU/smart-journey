from __future__ import annotations

import asyncio
import base64
import logging
import time
import uuid
from collections.abc import AsyncIterator

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models import AvatarConfig, InteractionLog, Session
from app.schemas.chat import (
    AudioOut,
    ConnectedOut,
    ErrorOut,
    PongOut,
    SystemOut,
    TextDeltaOut,
    TextDoneOut,
    VideoFrameOut,
)
from app.services import rag_service, sentiment_service
from app.services.voice_service import asr, tts_sentence_scheduler

logger = logging.getLogger(__name__)


async def create_session(db: AsyncSession, scenic_area_id: str) -> Session:
    session = Session(
        id=str(uuid.uuid4()),
        scenic_area_id=scenic_area_id,
        message_count=0,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def end_session(db: AsyncSession, session_id: str) -> None:
    from datetime import datetime
    stmt = (
        update(Session)
        .where(Session.id == session_id)
        .values(ended_at=datetime.utcnow())
    )
    await db.execute(stmt)
    await db.commit()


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
        "text": True,
        "voice": True,
        "avatar": True,
    }


async def handle_text_input(
    session_id: str,
    text: str,
    scenic_area_id: str,
) -> AsyncIterator[dict]:
    async with async_session() as db:
        await _save_message(db, session_id, "user", text, "text")
        await _increment_message_count(db, session_id)

    async def _text_stream() -> AsyncIterator[str]:
        async for token in rag_service.query(text):
            yield token

    full_text = ""
    token_index = 0

    async for token in _text_stream():
        full_text += token
        yield TextDeltaOut(content=token, index=token_index).model_dump()
        token_index += len(token)

    yield TextDoneOut(full_text=full_text).model_dump()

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


async def handle_full_pipeline(
    session_id: str,
    text: str,
    scenic_area_id: str,
    enable_voice: bool = True,
    enable_avatar: bool = True,
) -> AsyncIterator[dict]:
    async with async_session() as db:
        await _save_message(db, session_id, "user", text, "text")
        await _increment_message_count(db, session_id)

    avatar_config = None
    if enable_avatar:
        async with async_session() as db:
            from app.services.avatar_service import load_avatar_config
            avatar_config = await load_avatar_config(db, scenic_area_id)

    async def _text_stream() -> AsyncIterator[str]:
        async for token in rag_service.query(text):
            yield token

    full_text = ""
    token_index = 0

    if enable_voice:
        audio_stream = tts_sentence_scheduler(
            _text_stream(),
            voice=avatar_config.voice_id or "alex" if avatar_config else "alex",
            speed=avatar_config.voice_speed if avatar_config else 1.0,
        )

        import io
        sentence_audio_buffer = io.BytesIO()
        audio_index = 0

        async def _tee_text() -> AsyncIterator[str]:
            nonlocal full_text, token_index
            async for token in rag_service.query(text):
                full_text += token
                token_index += len(token)
                yield token

        voice_stream = tts_sentence_scheduler(
            _tee_text(),
            voice=avatar_config.voice_id or "alex" if avatar_config else "alex",
            speed=avatar_config.voice_speed if avatar_config else 1.0,
        )

        async for audio_chunk in voice_stream:
            audio_b64 = base64.b64encode(audio_chunk).decode()
            yield AudioOut(data=audio_b64, index=audio_index).model_dump()
            audio_index += 1

            if enable_avatar and avatar_config and avatar_config.avatar_url:
                from app.services.avatar_service import generate_frames_graceful
                async for frame in generate_frames_graceful(audio_chunk, avatar_config.avatar_url):
                    frame_b64 = base64.b64encode(frame).decode()
                    yield VideoFrameOut(
                        data=frame_b64,
                        timestamp=time.time(),
                    ).model_dump()
    else:
        async for token in rag_service.query(text):
            full_text += token
            yield TextDeltaOut(content=token, index=token_index).model_dump()
            token_index += len(token)

    yield TextDoneOut(full_text=full_text).model_dump()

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
