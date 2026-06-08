import pytest

from app.core.voice.tts_client import MockTTSClient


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
