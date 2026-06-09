from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services import voice_service


class MockASRClient:
    def __init__(self, result: str = "你好世界"):
        self._result = result

    async def transcribe(self, audio_data: bytes, format: str = "wav") -> str:
        return self._result


class MockTTSClient:
    def __init__(self, chunks: list[bytes] | None = None):
        self._chunks = chunks or [b"\xff\xfbaudio_data"]

    async def synthesize(
        self, text: str, voice: str = "alex", speed: float = 1.0, stream: bool = True
    ) -> AsyncIterator[bytes]:
        for chunk in self._chunks:
            yield chunk


class TestASR:
    @pytest.mark.asyncio
    async def test_asr_transcribes_audio(self):
        mock_asr = MockASRClient(result="灵山大佛很高")
        with patch.object(voice_service, "_get_asr", return_value=mock_asr):
            result = await voice_service.asr(b"fake_audio_data")
            assert result == "灵山大佛很高"

    @pytest.mark.asyncio
    async def test_asr_error_returns_empty(self):
        from app.core.voice.asr_client import ASRError

        mock_asr = MagicMock()
        mock_asr.transcribe = AsyncMock(side_effect=ASRError("failed"))
        with patch.object(voice_service, "_get_asr", return_value=mock_asr):
            result = await voice_service.asr(b"bad_data")
            assert result == ""


class TestTTSSentenceScheduler:
    @pytest.mark.asyncio
    async def test_splits_stream_into_sentences(self):
        audio_chunks = [b"chunk1", b"chunk2"]

        mock_tts = MockTTSClient(chunks=audio_chunks)
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            async def text_gen():
                for ch in "灵山大佛很高。梵宫很美。":
                    yield ch

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) > 0
            assert all(isinstance(c, bytes) for c in results)

    @pytest.mark.asyncio
    async def test_short_text_no_sentence_end(self):
        mock_tts = MockTTSClient(chunks=[b"audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            async def text_gen():
                yield "短文本没有句号"

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) > 0

    @pytest.mark.asyncio
    async def test_tts_error_skips_gracefully(self):
        from app.core.voice.tts_client import TTSError

        mock_tts = MagicMock()

        async def failing_synthesize(*args, **kwargs):
            raise TTSError("fail")
            yield  # noqa: unreachable

        mock_tts.synthesize = failing_synthesize
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            async def text_gen():
                for ch in "这是一个很长的句子，包含了很多内容。":
                    yield ch

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)
            assert results == []
