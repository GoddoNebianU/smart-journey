import pytest

from app.core.voice.tts_client import MockTTSClient, TTSClient, TTSError

VALID_VOICES = ["alex", "anna", "bella", "benjamin", "charles", "claire", "david", "diana"]
FULL_VOICE_EXAMPLE = "FunAudioLLM/CosyVoice2-0.5B:alex"


class TestMockTTSClient:
    @pytest.mark.asyncio
    async def test_stream_mode_yields_chunks(self):
        client = MockTTSClient()
        chunks = []
        async for chunk in client.synthesize("你好", stream=True):
            chunks.append(chunk)
        assert len(chunks) == 3
        assert all(isinstance(c, bytes) for c in chunks)

    @pytest.mark.asyncio
    async def test_non_stream_mode(self):
        client = MockTTSClient()
        chunks = []
        async for chunk in client.synthesize("你好", stream=False):
            chunks.append(chunk)
        assert len(chunks) == 1
        assert isinstance(chunks[0], bytes)

    @pytest.mark.asyncio
    async def test_yields_mp3_data(self):
        client = MockTTSClient()
        data = b""
        async for chunk in client.synthesize("测试", stream=True):
            data += chunk
        assert data[:2] == b"\xff\xfb"


class TestTTSClientVoiceResolution:
    def test_short_name_gets_prefixed(self):
        client = TTSClient(api_key="test", model="FunAudioLLM/CosyVoice2-0.5B")
        assert client._resolve_voice("alex") == FULL_VOICE_EXAMPLE

    def test_full_name_passes_through(self):
        client = TTSClient(api_key="test", model="FunAudioLLM/CosyVoice2-0.5B")
        assert client._resolve_voice(FULL_VOICE_EXAMPLE) == FULL_VOICE_EXAMPLE

    def test_all_valid_short_names_get_prefixed(self):
        client = TTSClient(api_key="test", model="FunAudioLLM/CosyVoice2-0.5B")
        for voice in VALID_VOICES:
            resolved = client._resolve_voice(voice)
            assert resolved == f"FunAudioLLM/CosyVoice2-0.5B:{voice}"
            assert "/" in resolved


class TestTTSClientHttpMock:
    @pytest.mark.asyncio
    async def test_non_200_raises_tts_error(self):
        from unittest.mock import AsyncMock, MagicMock, patch

        client = TTSClient(api_key="test-key")

        mock_response = AsyncMock()
        mock_response.status_code = 400
        mock_response.aread = AsyncMock(return_value=b'{"error":"bad"}')
        mock_response.aclose = AsyncMock()

        mock_http_client = AsyncMock()
        mock_http_client.send = AsyncMock(return_value=mock_response)
        mock_http_client.build_request = MagicMock(return_value=MagicMock())
        mock_http_client.__aenter__ = AsyncMock(return_value=mock_http_client)
        mock_http_client.__aexit__ = AsyncMock(return_value=False)

        with patch("app.core.voice.tts_client.httpx.AsyncClient", return_value=mock_http_client):
            with pytest.raises(TTSError) as exc_info:
                chunks = []
                async for chunk in client.synthesize("你好"):
                    chunks.append(chunk)
            assert exc_info.value.status_code == 400

    @pytest.mark.asyncio
    async def test_voice_in_payload_is_prefixed(self):
        from unittest.mock import AsyncMock, MagicMock, patch

        client = TTSClient(api_key="test-key")

        captured_payload = {}

        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.aiter_bytes = AsyncMock(return_value=AsyncMock())
        mock_response.aclose = AsyncMock()

        async def fake_aiter_bytes(chunk_size=4096):
            return
            yield

        mock_response.aiter_bytes = fake_aiter_bytes

        mock_http_client = AsyncMock()

        def capture_build(method, url, **kwargs):
            captured_payload.update(kwargs.get("json", {}))
            return MagicMock()

        mock_http_client.build_request = capture_build
        mock_http_client.send = AsyncMock(return_value=mock_response)
        mock_http_client.__aenter__ = AsyncMock(return_value=mock_http_client)
        mock_http_client.__aexit__ = AsyncMock(return_value=False)

        with patch("app.core.voice.tts_client.httpx.AsyncClient", return_value=mock_http_client):
            async for _ in client.synthesize("你好", voice="bella"):
                break

        assert captured_payload["voice"] == "FunAudioLLM/CosyVoice2-0.5B:bella"


@pytest.mark.integration
class TestTTSClientRealAPI:
    @pytest.mark.asyncio
    async def test_synthesize_returns_audio(self):
        from app.config import settings

        client = TTSClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.tts_model,
        )
        chunks = []
        total_bytes = 0
        async for chunk in client.synthesize("你好，欢迎来到景区", voice="alex", stream=True):
            assert isinstance(chunk, bytes)
            assert len(chunk) > 0
            chunks.append(chunk)
            total_bytes += len(chunk)
        assert len(chunks) >= 1
        assert total_bytes > 100

    @pytest.mark.asyncio
    async def test_all_voices_work(self):
        from app.config import settings

        client = TTSClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.tts_model,
        )
        for voice in VALID_VOICES:
            total = 0
            async for chunk in client.synthesize("测试", voice=voice, stream=True):
                total += len(chunk)
            assert total > 0, f"voice={voice} returned 0 bytes"

    @pytest.mark.asyncio
    async def test_invalid_voice_raises_error(self):
        from app.config import settings

        client = TTSClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.tts_model,
        )
        with pytest.raises(TTSError) as exc_info:
            async for _ in client.synthesize("测试", voice="nonexistent_voice"):
                pass
        assert exc_info.value.status_code == 400

    @pytest.mark.asyncio
    async def test_non_stream_mode(self):
        from app.config import settings

        client = TTSClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.tts_model,
        )
        chunks = []
        async for chunk in client.synthesize("你好", voice="alex", stream=False):
            chunks.append(chunk)
        assert len(chunks) == 1
        assert len(chunks[0]) > 100
