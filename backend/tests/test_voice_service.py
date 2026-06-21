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


class TestGetAsrTtsInit:
    """覆盖 _get_asr / _get_tts 在 client 为 None 时实例化的分支（line 25-42）。"""

    def test_get_asr_initializes_client_when_none(self):
        with (
            patch.object(voice_service, "_asr_client", None),
            patch("app.services.voice_service.ASRClient") as mock_ctor,
            patch("app.services.voice_service.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "k"
            mock_settings.siliconflow_base_url = "u"
            mock_settings.asr_model = "m"
            instance = MagicMock()
            mock_ctor.return_value = instance

            result = voice_service._get_asr()

            mock_ctor.assert_called_once_with(api_key="k", base_url="u", model="m")
            assert result is instance

    def test_get_asr_returns_cached_client(self):
        cached = MagicMock()
        with patch.object(voice_service, "_asr_client", cached):
            with patch("app.services.voice_service.ASRClient") as mock_ctor:
                result = voice_service._get_asr()
                assert result is cached
                mock_ctor.assert_not_called()

    def test_get_tts_initializes_client_when_none(self):
        with (
            patch.object(voice_service, "_tts_client", None),
            patch("app.services.voice_service.TTSClient") as mock_ctor,
            patch("app.services.voice_service.settings") as mock_settings,
        ):
            mock_settings.siliconflow_api_key = "k"
            mock_settings.siliconflow_base_url = "u"
            mock_settings.tts_model = "m"
            instance = MagicMock()
            mock_ctor.return_value = instance

            result = voice_service._get_tts()

            mock_ctor.assert_called_once_with(api_key="k", base_url="u", model="m")
            assert result is instance

    def test_get_tts_returns_cached_client(self):
        cached = MagicMock()
        with patch.object(voice_service, "_tts_client", cached):
            with patch("app.services.voice_service.TTSClient") as mock_ctor:
                result = voice_service._get_tts()
                assert result is cached
                mock_ctor.assert_not_called()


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

    @pytest.mark.asyncio
    async def test_buffer_reaches_max_len_without_sentence_end(self):
        """buffer 长度 >= MAX_SENTENCE_LEN 且无句末标点时应直接 flush 整个 buffer（line 102-105）。"""
        mock_tts = MockTTSClient(chunks=[b"max-buf-audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            long_text = "字" * voice_service.MAX_SENTENCE_LEN

            async def text_gen():
                yield long_text

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) > 0

    @pytest.mark.asyncio
    async def test_sentence_longer_than_max_len_is_chunked(self):
        """单句长度 > MAX_SENTENCE_LEN 时应按 MAX_SENTENCE_LEN 分块合成（line 90-100）。"""
        mock_tts = MockTTSClient(chunks=[b"chunk-audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            long_text = "字" * (voice_service.MAX_SENTENCE_LEN + 50) + "。"

            async def text_gen():
                yield long_text

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) >= 2

    @pytest.mark.asyncio
    async def test_whitespace_only_buffer_is_skipped(self):
        """buffer 仅含空白时 _flush 内部 line 68 `if not sentence.strip(): return` 跳过。"""
        mock_tts = MockTTSClient(chunks=[b"audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            async def text_gen():
                yield " " * voice_service.MAX_SENTENCE_LEN

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert results == []

    @pytest.mark.asyncio
    async def test_remaining_buffer_flushed_at_end_of_stream(self):
        """流结束时 buffer 内剩余文本（无句号、长度 < MAX）应被 flush（line 108-109）。"""
        mock_tts = MockTTSClient(chunks=[b"tail-audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            async def text_gen():
                yield "结束前的尾巴文本"

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) > 0

    @pytest.mark.asyncio
    async def test_sentence_within_max_len_is_flushed_directly(self):
        """split_pos > 0 且 sentence 长度 <= MAX_SENTENCE_LEN 时走标准 flush 路径（line 99-100）。"""
        mock_tts = MockTTSClient(chunks=[b"std-audio"])
        with patch.object(voice_service, "_get_tts", return_value=mock_tts):
            text = "字" * (voice_service.MIN_SENTENCE_LEN + 5) + "。"

            async def text_gen():
                yield text

            results = []
            async for chunk in voice_service.tts_sentence_scheduler(text_gen()):
                results.append(chunk)

            assert len(results) > 0
