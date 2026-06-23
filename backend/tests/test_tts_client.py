import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.core.voice.tts_client import MockTTSClient, TTSClient, TTSError


class TestMockTTSClient:
    @pytest.mark.asyncio
    async def test_synthesize_yields_audio(self):
        client = MockTTSClient()
        chunks = []
        async for chunk in client.synthesize("你好"):
            chunks.append(chunk)
        assert len(chunks) >= 1
        assert all(isinstance(c, bytes) for c in chunks)

    @pytest.mark.asyncio
    async def test_yields_mp3_data(self):
        client = MockTTSClient()
        data = b""
        async for chunk in client.synthesize("测试"):
            data += chunk
        assert data[:2] == b"\xff\xfb"


class TestTTSClientPayload:
    @pytest.mark.asyncio
    async def test_synthesize_sends_dashscope_payload_and_downloads_audio(self):
        client = TTSClient(api_key="test-key", model="qwen3-tts-flash")

        captured = {}

        mock_tts_response = MagicMock()
        mock_tts_response.status_code = 200
        mock_tts_response.json.return_value = {
            "output": {"audio": {"url": "https://example.com/audio.wav"}}
        }

        mock_audio_response = MagicMock()
        mock_audio_response.status_code = 200
        mock_audio_response.content = b"WAV_BYTES"

        mock_http_client = AsyncMock()

        async def fake_post(url, **kwargs):
            captured["post_url"] = url
            captured["payload"] = kwargs.get("json", {})
            return mock_tts_response

        async def fake_get(url, **kwargs):
            captured["get_url"] = url
            return mock_audio_response

        mock_http_client.post = fake_post
        mock_http_client.get = fake_get
        mock_http_client.__aenter__ = AsyncMock(return_value=mock_http_client)
        mock_http_client.__aexit__ = AsyncMock(return_value=False)

        with patch("app.core.voice.tts_client.httpx.AsyncClient", return_value=mock_http_client):
            chunks = []
            async for chunk in client.synthesize("你好", voice="Cherry"):
                chunks.append(chunk)

        assert captured["payload"]["model"] == "qwen3-tts-flash"
        assert captured["payload"]["input"]["text"] == "你好"
        assert captured["payload"]["input"]["voice"] == "Cherry"
        assert captured["payload"]["input"]["language_type"] == "Chinese"
        assert captured["get_url"] == "https://example.com/audio.wav"
        assert chunks == [b"WAV_BYTES"]


class TestTTSClientHttpMock:
    @pytest.mark.asyncio
    async def test_non_200_raises_tts_error(self):
        client = TTSClient(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = '{"error":"bad"}'

        mock_http_client = AsyncMock()
        mock_http_client.post = AsyncMock(return_value=mock_response)
        mock_http_client.__aenter__ = AsyncMock(return_value=mock_http_client)
        mock_http_client.__aexit__ = AsyncMock(return_value=False)

        with patch("app.core.voice.tts_client.httpx.AsyncClient", return_value=mock_http_client):
            with pytest.raises(TTSError) as exc_info:
                async for _ in client.synthesize("你好"):
                    pass
            assert exc_info.value.status_code == 400

    @pytest.mark.asyncio
    async def test_missing_audio_url_raises_error(self):
        client = TTSClient(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"output": {"audio": {}}}

        mock_http_client = AsyncMock()
        mock_http_client.post = AsyncMock(return_value=mock_response)
        mock_http_client.__aenter__ = AsyncMock(return_value=mock_http_client)
        mock_http_client.__aexit__ = AsyncMock(return_value=False)

        with patch("app.core.voice.tts_client.httpx.AsyncClient", return_value=mock_http_client):
            with pytest.raises(TTSError):
                async for _ in client.synthesize("你好"):
                    pass


@pytest.mark.integration
class TestTTSClientRealAPI:
    @pytest.mark.asyncio
    async def test_synthesize_returns_audio(self):
        from app.config import settings

        client = TTSClient(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
            model=settings.tts_model,
        )
        chunks = []
        async for chunk in client.synthesize("你好，欢迎来到景区", voice="Cherry"):
            assert isinstance(chunk, bytes)
            assert len(chunk) > 0
            chunks.append(chunk)
        assert len(chunks) == 1
