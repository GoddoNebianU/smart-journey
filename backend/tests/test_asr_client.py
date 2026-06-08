import pytest

from app.core.voice.asr_client import ASRClient, ASRError, MockASRClient


class TestMockASRClient:
    @pytest.mark.asyncio
    async def test_transcribe_returns_preset(self):
        client = MockASRClient("测试识别结果")
        result = await client.transcribe(b"fake audio data")
        assert result == "测试识别结果"

    @pytest.mark.asyncio
    async def test_transcribe_default_preset(self):
        client = MockASRClient()
        result = await client.transcribe(b"audio")
        assert result == "这是一段模拟的语音识别结果"
