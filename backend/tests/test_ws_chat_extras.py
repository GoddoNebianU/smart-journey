"""WebSocket chat.py 边界分支测试（INVALID_JSON / UNKNOWN_TYPE / audio / 异常处理）。

策略：将 chat.py 内的 `async_session` mock 为 AsyncMock 上下文管理器，
避免 TestClient 同步 portal 与 pytest-asyncio event loop 跨 loop 共享 engine 导致死锁。
"""
import base64
from contextlib import contextmanager
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from fastapi import FastAPI
from starlette.testclient import TestClient

from app.api.chat import _safe_send, router as chat_router


@pytest_asyncio.fixture
async def ws_app():
    app = FastAPI()
    app.include_router(chat_router)
    return app


def _mock_async_session_ctx():
    """构造一个可 `async with` 的 mock：__aenter__ 返回 AsyncMock，__aexit__ 返回 None。"""
    session_mock = AsyncMock()
    ctx = MagicMock()
    ctx.__aenter__ = AsyncMock(return_value=session_mock)
    ctx.__aexit__ = AsyncMock(return_value=None)
    factory = MagicMock(return_value=ctx)
    return factory, session_mock


def _default_chat_patches(**overrides):
    """统一的 patch 上下文管理器组：禁用 chat.py + chat_service.py 内的 async_session 访问。"""
    chat_session_factory, chat_session = _mock_async_session_ctx()
    svc_session_factory, svc_session = _mock_async_session_ctx()
    end_session_mock = overrides.pop("end_session", AsyncMock())
    create_session_mock = overrides.pop(
        "create_session", _default_create_session()
    )
    handle_text = overrides.pop("handle_text_input", None)
    handle_audio = overrides.pop("handle_audio_input", None)

    @contextmanager
    def _ctx():
        with (
            patch("app.api.chat.async_session", chat_session_factory),
            patch("app.services.chat_service.async_session", svc_session_factory),
            patch(
                "app.services.chat_service.create_session",
                create_session_mock,
            ),
            patch("app.services.chat_service.end_session", end_session_mock),
            patch("app.config.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "test"
            mock_settings.siliconflow_base_url = "https://api.siliconflow.cn/v1"
            mock_settings.admin_api_key = "test-admin"
            if handle_text is not None:
                with patch(
                    "app.services.chat_service.handle_text_input",
                    side_effect=handle_text,
                ):
                    yield
            elif handle_audio is not None:
                with patch(
                    "app.services.chat_service.handle_audio_input",
                    side_effect=handle_audio,
                ):
                    yield
            else:
                yield

    return _ctx


def _default_create_session():
    fake_session = AsyncMock()
    fake_session.id = "sess-1"
    return AsyncMock(return_value=fake_session)


class TestSafeSend:
    @pytest.mark.asyncio
    async def test_safe_send_returns_true_on_success(self):
        ws = AsyncMock()
        ws.send_json = AsyncMock()
        result = await _safe_send(ws, {"type": "test"})
        assert result is True
        ws.send_json.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_safe_send_returns_false_on_exception(self):
        ws = AsyncMock()
        ws.send_json = AsyncMock(side_effect=RuntimeError("disconnected"))
        result = await _safe_send(ws, {"type": "test"})
        assert result is False


class TestWsChatBranches:
    @pytest.mark.asyncio
    async def test_missing_area_with_empty_param_returns_error(self, ws_app):
        client = TestClient(ws_app)
        with client.websocket_connect("/ws/chat?scenic_area_id=") as ws:
            msg = ws.receive_json()
            assert msg["type"] == "error"
            assert msg["code"] == "MISSING_AREA"

    @pytest.mark.asyncio
    async def test_invalid_json_returns_error(self, ws_app):
        with _default_chat_patches()():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_text("{not valid json")
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "INVALID_JSON"

    @pytest.mark.asyncio
    async def test_unknown_message_type_returns_error(self, ws_app):
        with _default_chat_patches()():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({"type": "unknown_type"})
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "UNKNOWN_TYPE"
                assert "unknown_type" in error["message"]

    @pytest.mark.asyncio
    async def test_audio_message_returns_reply(self, ws_app):
        async def fake_handle_audio(session_id, audio_bytes, scenic_area_id):
            yield {"type": "message", "full_text": "你好", "audio_url": "/audio/x.mp3"}

        with _default_chat_patches(handle_audio_input=fake_handle_audio)():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({
                    "type": "audio",
                    "data": base64.b64encode(b"fake-audio").decode(),
                })
                reply = ws.receive_json()
                assert reply["type"] == "message"
                assert reply["full_text"] == "你好"

    @pytest.mark.asyncio
    async def test_empty_audio_returns_error(self, ws_app):
        with _default_chat_patches()():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({"type": "audio", "data": ""})
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "EMPTY_AUDIO"

    @pytest.mark.asyncio
    async def test_audio_handle_error_returns_graceful_error(self, ws_app):
        async def failing_audio(*args, **kwargs):
            raise RuntimeError("asr down")
            yield  # noqa

        with _default_chat_patches(handle_audio_input=failing_audio)():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({
                    "type": "audio",
                    "data": base64.b64encode(b"x").decode(),
                })
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "AUDIO_ERROR"

    @pytest.mark.asyncio
    async def test_text_handle_error_returns_graceful_error(self, ws_app):
        async def failing_text(*args, **kwargs):
            raise RuntimeError("llm down")
            yield  # noqa

        with _default_chat_patches(handle_text_input=failing_text)():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                ws.receive_json()
                ws.send_json({"type": "text", "content": "你好"})
                error = ws.receive_json()
                assert error["type"] == "error"
                assert error["code"] == "CHAT_ERROR"

    @pytest.mark.asyncio
    async def test_create_session_exception_logs_and_closes(self, ws_app):
        with _default_chat_patches(
            create_session=AsyncMock(side_effect=RuntimeError("db down"))
        )():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area"):
                pass

    @pytest.mark.asyncio
    async def test_end_session_exception_is_swallowed(self, ws_app):
        with _default_chat_patches(
            end_session=AsyncMock(side_effect=RuntimeError("end session failed"))
        )():
            client = TestClient(ws_app)
            with client.websocket_connect("/ws/chat?scenic_area_id=test-area") as ws:
                data = ws.receive_json()
                assert data["type"] == "connected"
