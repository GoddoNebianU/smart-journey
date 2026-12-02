from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.models import InteractionLog, ScenicArea, Session
from app.services import chat_service


@pytest_asyncio.fixture
async def seeded_session(db):
    area = ScenicArea(id="cs-area", name="聊天测试景区")
    db.add(area)
    await db.flush()
    session = Session(id="sess-1", scenic_area_id="cs-area", message_count=0)
    db.add(session)
    await db.commit()
    return session


@pytest_asyncio.fixture
async def mock_async_session(seeded_session):
    from tests.conftest import TestSession

    with patch("app.services.chat_service.async_session", TestSession):
        yield


class TestCreateSession:
    @pytest.mark.asyncio
    async def test_creates_session(self, db):
        area = ScenicArea(id="cs-area2", name="景区2")
        db.add(area)
        await db.flush()

        session = await chat_service.create_session(db, "cs-area2")
        assert session.id is not None
        assert session.scenic_area_id == "cs-area2"
        assert session.message_count == 0


class TestEndSession:
    @pytest.mark.asyncio
    async def test_ends_session(self, db, seeded_session):
        await chat_service.end_session(db, "sess-1")
        result = await db.execute(select(Session).where(Session.id == "sess-1"))
        updated = result.scalar_one()
        assert updated.ended_at is not None


class TestHandleTextInput:
    @pytest.fixture
    def mock_tts(self):
        """屏蔽真实 TTS 网络调用，返回固定音频块。"""

        async def fake_synthesize(self, text, voice="Cherry", speed=1.0):
            yield b"fake-audio"

        with patch("app.core.voice.tts_client.TTSClient.synthesize", fake_synthesize):
            yield

    @pytest.mark.asyncio
    async def test_yields_message(self, seeded_session, mock_async_session, mock_tts):
        async def fake_query(question, history=None, scenic_area_id=None):
            yield "你好"
            yield "，"
            yield "世界"

        with patch.object(chat_service.rag_service, "query", side_effect=fake_query):
            with patch.object(chat_service.sentiment_service, "fire_and_forget"):
                messages = []
                async for msg in chat_service.handle_text_input(
                    "sess-1", "测试问题", "cs-area"
                ):
                    messages.append(msg)

        assert len(messages) == 1
        assert messages[0]["type"] == "message"
        assert messages[0]["full_text"] == "你好，世界"
        assert messages[0]["audio_url"] is not None

    @pytest.mark.asyncio
    async def test_saves_messages_to_db(self, seeded_session, mock_async_session, mock_tts):
        async def fake_query(question, history=None, scenic_area_id=None):
            yield "回答内容"

        with patch.object(chat_service.rag_service, "query", side_effect=fake_query):
            with patch.object(chat_service.sentiment_service, "fire_and_forget"):
                async for _ in chat_service.handle_text_input(
                    "sess-1", "测试", "cs-area"
                ):
                    pass

        from tests.conftest import TestSession
        async with TestSession() as verify_db:
            result = await verify_db.execute(
                select(InteractionLog).where(InteractionLog.session_id == "sess-1")
            )
            logs = result.scalars().all()
            assert len(logs) >= 1


class TestGetCapabilities:
    def test_returns_capability_dict(self):
        caps = chat_service.get_capabilities()
        assert "asr_available" in caps
        assert "tts_available" in caps
        assert "avatar_active" in caps
