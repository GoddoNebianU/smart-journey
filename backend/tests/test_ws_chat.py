from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from fastapi import FastAPI
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.api.chat import router as chat_router
from app.database import Base
from tests.conftest import TestSession, test_engine


@pytest_asyncio.fixture(autouse=True)
async def ws_setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture
async def ws_app():
    app = FastAPI()
    app.include_router(chat_router)
    return app


class TestWsChat:
    @pytest.mark.asyncio
    async def test_connect_sends_capabilities(self, ws_app):
        fake_session = AsyncMock()
        fake_session.id = "sess-1"

        with (
            patch("app.services.chat_service.create_session", return_value=fake_session),
            patch("app.services.chat_service.async_session", TestSession),
            patch("app.config.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "test"
            mock_settings.siliconflow_base_url = "https://api.siliconflow.cn/v1"
            mock_settings.admin_api_key = "test-admin"

            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                data = ws.receive_json()
                assert data["type"] == "connected"
                assert "capabilities" in data

    @pytest.mark.asyncio
    async def test_text_message_returns_reply(self, ws_app):
        fake_session = AsyncMock()
        fake_session.id = "sess-1"

        async def fake_handle_text(
            session_id: str, text: str, scenic_area_id: str
        ) -> AsyncIterator[dict]:
            yield {"type": "message", "full_text": "你好世界", "audio_url": "/api/audio/test.mp3"}

        with (
            patch("app.services.chat_service.create_session", return_value=fake_session),
            patch(
                "app.services.chat_service.handle_text_input",
                side_effect=fake_handle_text,
            ),
            patch("app.services.chat_service.async_session", TestSession),
            patch("app.config.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "test"
            mock_settings.siliconflow_base_url = "https://api.siliconflow.cn/v1"
            mock_settings.admin_api_key = "test-admin"

            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()  # connected

                ws.send_json({"type": "text", "content": "你好"})
                reply = ws.receive_json()
                assert reply["type"] == "message"
                assert reply["full_text"] == "你好世界"
                assert reply["audio_url"] == "/api/audio/test.mp3"

    @pytest.mark.asyncio
    async def test_empty_text_returns_error(self, ws_app):
        fake_session = AsyncMock()
        fake_session.id = "sess-1"

        with (
            patch("app.services.chat_service.create_session", return_value=fake_session),
            patch("app.services.chat_service.async_session", TestSession),
            patch("app.config.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "test"
            mock_settings.siliconflow_base_url = "https://api.siliconflow.cn/v1"
            mock_settings.admin_api_key = "test-admin"

            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({"type": "text", "content": ""})
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "EMPTY_TEXT"

    @pytest.mark.asyncio
    async def test_ping_pong(self, ws_app):
        fake_session = AsyncMock()
        fake_session.id = "sess-1"

        with (
            patch("app.services.chat_service.create_session", return_value=fake_session),
            patch("app.services.chat_service.async_session", TestSession),
            patch("app.config.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "test"
            mock_settings.siliconflow_base_url = "https://api.siliconflow.cn/v1"
            mock_settings.admin_api_key = "test-admin"

            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({"type": "ping"})
                pong = ws.receive_json()
                assert pong == {"type": "pong"}

    @pytest.mark.asyncio
    async def test_missing_area_returns_error(self, ws_app):
        client = TestClient(ws_app)
        with pytest.raises(WebSocketDisconnect) as exc:
            with client.websocket_connect("/ws/chat"):
                pass
        assert exc.value.code == 1008
