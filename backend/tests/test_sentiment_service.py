from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services import sentiment_service


def _make_llm_response(content: str):
    return {
        "choices": [
            {"message": {"content": content}}
        ]
    }


@pytest.fixture
def mock_db_session():
    with patch("app.services.sentiment_service.async_session") as mock_session_cls:
        session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)
        yield session


@pytest.fixture
def mock_httpx():
    with patch("app.services.sentiment_service.httpx.AsyncClient") as mock_cls:
        instance = AsyncMock()
        mock_cls.return_value.__aenter__ = AsyncMock(return_value=instance)
        mock_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        resp = MagicMock()
        resp.json.return_value = _make_llm_response("positive")
        resp.raise_for_status = lambda: None
        instance.post = AsyncMock(return_value=resp)
        yield instance, resp


class TestAnalyzeSentiment:
    @pytest.mark.asyncio
    async def test_positive(self, mock_db_session, mock_httpx):
        _, resp = mock_httpx
        resp.json.return_value = _make_llm_response("positive")
        await sentiment_service.analyze_sentiment("log-1", "太棒了，风景很美")
        mock_db_session.execute.assert_called_once()
        mock_db_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_negative(self, mock_db_session, mock_httpx):
        _, resp = mock_httpx
        resp.json.return_value = _make_llm_response("negative")
        await sentiment_service.analyze_sentiment("log-2", "服务太差了")
        mock_db_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_neutral(self, mock_db_session, mock_httpx):
        _, resp = mock_httpx
        resp.json.return_value = _make_llm_response("neutral")
        await sentiment_service.analyze_sentiment("log-3", "还行吧")
        mock_db_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_invalid_label_defaults_neutral(self, mock_db_session, mock_httpx):
        _, resp = mock_httpx
        resp.json.return_value = _make_llm_response("happy")
        await sentiment_service.analyze_sentiment("log-4", "开心")
        assert mock_db_session.execute.call_count == 1
        assert mock_db_session.commit.call_count == 1

    @pytest.mark.asyncio
    async def test_error_does_not_raise(self, mock_db_session):
        with patch("app.services.sentiment_service.httpx.AsyncClient") as mock_cls:
            instance = AsyncMock()
            mock_cls.return_value.__aenter__ = AsyncMock(return_value=instance)
            mock_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            async def _fail_post(*args, **kwargs):
                raise Exception("network error")

            instance.post = _fail_post
            await sentiment_service.analyze_sentiment("log-5", "test")


class TestFireAndForget:
    def test_fire_and_forget_does_not_block(self):
        with patch("app.services.sentiment_service._safe_analyze", new_callable=AsyncMock):
            sentiment_service.fire_and_forget("log-6", "测试内容")


class TestCallLlm:
    @pytest.mark.asyncio
    async def test_extracts_positive(self):
        with patch("app.services.sentiment_service.httpx.AsyncClient") as mock_cls:
            instance = AsyncMock()
            mock_cls.return_value.__aenter__ = AsyncMock(return_value=instance)
            mock_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            resp = MagicMock()
            resp.json.return_value = _make_llm_response("positive")
            resp.raise_for_status = lambda: None
            instance.post = AsyncMock(return_value=resp)

            result = await sentiment_service._call_llm("很棒")
            assert result == "positive"

    @pytest.mark.asyncio
    async def test_defaults_neutral_on_unrecognized(self):
        with patch("app.services.sentiment_service.httpx.AsyncClient") as mock_cls:
            instance = AsyncMock()
            mock_cls.return_value.__aenter__ = AsyncMock(return_value=instance)
            mock_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            resp = MagicMock()
            resp.json.return_value = _make_llm_response("unknown response")
            resp.raise_for_status = lambda: None
            instance.post = AsyncMock(return_value=resp)

            result = await sentiment_service._call_llm("test")
            assert result == "neutral"
