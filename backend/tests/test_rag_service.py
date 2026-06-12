from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services import rag_service
from app.services.rag_service import (
    FALLBACK_ERROR,
    FALLBACK_LOW_REL,
    FALLBACK_NO_KB,
    FILTER_THRESHOLD,
    RELEVANCE_THRESHOLD,
    RRF_K,
    TOP_K,
    MAX_CONTEXT_CHUNKS,
    TOP_CANDIDATES,
)

# ── helpers ──────────────────────────────────────────────────────────────


async def _collect(async_iter: AsyncIterator[str]) -> str:
    parts: list[str] = []
    async for item in async_iter:
        parts.append(item)
    return "".join(parts)


class _AsyncIterableLines:
    """Wraps a list of strings so it can be consumed via ``async for``."""

    def __init__(self, lines: list[str]) -> None:
        self._lines = lines
        self._pos = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self._pos >= len(self._lines):
            raise StopAsyncIteration
        line = self._lines[self._pos]
        self._pos += 1
        return line


def _make_stream_mock(sse_lines: list[str]):
    """Create a mock httpx.AsyncClient that yields SSE lines.

    Returns a mock suitable for patching ``httpx.AsyncClient``.
    The mock acts as an async context manager whose __aenter__ returns a
    client mock; that client's ``.stream()`` returns an async context
    manager whose __aenter__ returns a response mock with ``aiter_lines``.
    """
    mock_response = MagicMock()
    mock_response.aiter_lines = MagicMock(return_value=_AsyncIterableLines(sse_lines))
    mock_response.raise_for_status = MagicMock()

    # client.stream("POST", ...) → async context manager → response
    stream_ctx = AsyncMock()
    stream_ctx.__aenter__.return_value = mock_response

    mock_client = MagicMock()
    mock_client.stream.return_value = stream_ctx

    # AsyncClient() → async context manager → mock_client
    client_ctx = AsyncMock()
    client_ctx.__aenter__.return_value = mock_client
    return client_ctx


# ── build_index tests ───────────────────────────────────────────────────


class TestBuildIndex:
    @pytest.mark.asyncio
    async def test_build_index_empty(self):
        """DB returns no chunks → _index_built becomes True, faiss/bm25 not called."""
        mock_db = MagicMock()
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_db.execute = AsyncMock(return_value=mock_result)

        mock_ctx = AsyncMock()
        mock_ctx.__aenter__.return_value = mock_db
        mock_ctx.__aexit__.return_value = None

        with patch.object(rag_service, "_index_built", False), \
             patch.object(rag_service, "_chunks_data", []), \
             patch.object(rag_service._bm25, "build") as mock_bm25_build, \
             patch.object(rag_service._faiss, "build") as mock_faiss_build, \
             patch("app.services.rag_service.async_session", return_value=mock_ctx):
            await rag_service.build_index()
            # Assertions MUST be inside the with block: patch.object restores
            # the original value on exit.
            assert rag_service._index_built is True
            assert rag_service._chunks_data == []
            mock_bm25_build.assert_not_called()
            mock_faiss_build.assert_not_called()

    @pytest.mark.asyncio
    async def test_build_index_with_chunks(self):
        """DB returns chunks → _faiss.build and _bm25.build are called."""
        fake_chunk = MagicMock()
        fake_chunk.content = "测试内容"
        fake_chunk.doc_id = "doc-1"
        fake_chunk.chunk_index = 0
        fake_chunk.faiss_id = 1
        fake_filename = "test.pdf"
        row = (fake_chunk, fake_filename)

        mock_db = MagicMock()
        mock_result = MagicMock()
        mock_result.all.return_value = [row, row]
        mock_db.execute = AsyncMock(return_value=mock_result)

        mock_ctx = AsyncMock()
        mock_ctx.__aenter__.return_value = mock_db
        mock_ctx.__aexit__.return_value = None

        with patch.object(rag_service, "_index_built", False), \
             patch.object(rag_service, "_chunks_data", []), \
             patch.object(rag_service._bm25, "build") as mock_bm25_build, \
             patch.object(rag_service._faiss, "build") as mock_faiss_build, \
             patch("app.services.rag_service.async_session", return_value=mock_ctx):
            await rag_service.build_index()
            assert rag_service._index_built is True
            assert len(rag_service._chunks_data) == 2
            assert rag_service._chunks_data[0]["content"] == "测试内容"
            assert rag_service._chunks_data[0]["source_filename"] == "test.pdf"
            mock_bm25_build.assert_called_once()
            mock_faiss_build.assert_called_once()
            texts = mock_bm25_build.call_args[0][0]
            assert texts == ["测试内容", "测试内容"]


# ── query tests ─────────────────────────────────────────────────────────


class TestQuery:
    @pytest.mark.asyncio
    async def test_query_cache_hit(self):
        """Cache returns answer → cached text yielded immediately."""
        cached_answer = "这是缓存的回答"

        with patch.object(rag_service._answer_cache, "get", return_value=cached_answer) as mock_get:
            result = await _collect(rag_service.query("景区在哪里"))

        assert result == cached_answer
        mock_get.assert_called_once_with("景区在哪里")

    @pytest.mark.asyncio
    async def test_query_no_index(self):
        """Index not built → FALLBACK_NO_KB yielded."""
        with patch.object(rag_service, "_index_built", False), \
             patch.object(rag_service, "_chunks_data", []), \
             patch.object(rag_service._answer_cache, "get", return_value=None):
            result = await _collect(rag_service.query("任何问题"))

        assert result == FALLBACK_NO_KB

    @pytest.mark.asyncio
    async def test_query_no_chunks(self):
        """Index built but no chunks → FALLBACK_NO_KB yielded."""
        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", []), \
             patch.object(rag_service._answer_cache, "get", return_value=None):
            result = await _collect(rag_service.query("任何问题"))

        assert result == FALLBACK_NO_KB

    @pytest.mark.asyncio
    async def test_query_low_relevance_fallback(self, mock_settings):
        """FAISS returns low scores → _stream_llm_general called, fallback reply."""
        fake_general_stream = AsyncMock()
        fake_general_stream.__aiter__.return_value = iter(["通用", "回答"])

        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", [{"content": "x"}] * 5), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1]), \
             patch.object(rag_service._faiss, "query", return_value=([0, 1], [0.4, 0.3])), \
             patch.object(rag_service, "_stream_llm_general", return_value=fake_general_stream):
            result = await _collect(rag_service.query("某个问题"))

        assert result == "通用回答"
        # FAISS top score 0.4 < RELEVANCE_THRESHOLD (0.5) → falls back to general

    @pytest.mark.asyncio
    async def test_query_rrf_normal(self, mock_settings):
        """Both indices return results → RRF scoring → _stream_llm called, cache set."""
        chunks = [{"content": f"chunk-{i}", "source_filename": f"doc-{i}"} for i in range(20)]

        fake_llm_stream = AsyncMock()
        fake_llm_stream.__aiter__.return_value = iter(["基于", "资料", "回答"])

        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", chunks), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1, 2, 3, 4, 5]), \
             patch.object(rag_service._faiss, "query", return_value=(
                 [0, 1, 2, 3, 4, 5],
                 [0.8, 0.75, 0.7, 0.65, 0.6, 0.55],
             )), \
             patch.object(rag_service, "_stream_llm", return_value=fake_llm_stream) as mock_stream_llm, \
             patch.object(rag_service._answer_cache, "set") as mock_cache_set:
            result = await _collect(rag_service.query("景区开放时间"))

        assert "基于资料回答" == result
        mock_stream_llm.assert_called_once()
        user_prompt = mock_stream_llm.call_args[0][0]
        assert "chunk-0" in user_prompt
        assert "景区开放时间" in user_prompt

        mock_cache_set.assert_called_once()
        # _answer_cache.set(question, full_text, relevance=top_score)
        # relevance is a keyword argument
        assert mock_cache_set.call_args.args[0] == "景区开放时间"
        assert mock_cache_set.call_args.args[1] == "基于资料回答"
        assert mock_cache_set.call_args.kwargs["relevance"] == 0.8

    @pytest.mark.asyncio
    async def test_query_llm_error(self, mock_settings):
        """_stream_llm raises Exception → FALLBACK_ERROR yielded."""
        chunks = [{"content": f"chunk-{i}", "source_filename": f"doc-{i}"} for i in range(20)]

        async def raise_error(_prompt):
            raise RuntimeError("LLM call failed")
            yield  # unreachable

        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", chunks), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1, 2]), \
             patch.object(rag_service._faiss, "query", return_value=(
                 [0, 1, 2], [0.85, 0.8, 0.75],
             )), \
             patch.object(rag_service, "_stream_llm", new=raise_error):
            result = await _collect(rag_service.query("任何问题"))

        assert result == FALLBACK_ERROR

    @pytest.mark.asyncio
    async def test_query_llm_error_partial(self, mock_settings):
        """_stream_llm yields some tokens then raises → partial text, no fallback appended."""
        chunks = [{"content": f"chunk-{i}", "source_filename": f"doc-{i}"} for i in range(20)]

        async def partial_then_error(_prompt):
            yield "部分"
            yield "回答"
            raise RuntimeError("mid-stream failure")

        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", chunks), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1, 2]), \
             patch.object(rag_service._faiss, "query", return_value=(
                 [0, 1, 2], [0.85, 0.8, 0.75],
             )), \
             patch.object(rag_service, "_stream_llm", new=partial_then_error):
            result = await _collect(rag_service.query("任何问题"))

        # partial text yielded, then error caught; full_text is non-empty so
        # FALLBACK_ERROR is NOT appended – just returns.
        assert result == "部分回答"

    @pytest.mark.asyncio
    async def test_query_no_candidates_after_filter(self, mock_settings):
        """FAISS scores below FILTER_THRESHOLD (0.3) → fallback to general."""
        chunks = [{"content": f"chunk-{i}", "source_filename": f"doc-{i}"} for i in range(10)]
        fake_general_stream = AsyncMock()
        fake_general_stream.__aiter__.return_value = iter(["降级", "回复"])

        # scores 0.25 < FILTER_THRESHOLD (0.3), so candidates list stays empty
        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", chunks), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1, 2]), \
             patch.object(rag_service._faiss, "query", return_value=(
                 [0, 1, 2],
                 [0.25, 0.25, 0.25],
             )), \
             patch.object(rag_service, "_stream_llm_general", return_value=fake_general_stream):
            result = await _collect(rag_service.query("复杂问题"))

        assert result == "降级回复"

    @pytest.mark.asyncio
    async def test_query_with_scenic_area_id(self, mock_settings):
        """scenic_area_id triggers DB lookup for area name and assistant name."""
        chunks = [{"content": f"chunk-{i}", "source_filename": f"doc-{i}"} for i in range(20)]
        fake_llm_stream = AsyncMock()
        fake_llm_stream.__aiter__.return_value = iter(["回答"])

        mock_area = MagicMock()
        mock_area.name = "测试景区"
        mock_db = MagicMock()
        call1 = MagicMock()
        call1.scalar_one_or_none.return_value = mock_area
        call2 = MagicMock()
        call2.scalar_one_or_none.return_value = None
        mock_db.execute = AsyncMock(side_effect=[call1, call2])

        mock_ctx = AsyncMock()
        mock_ctx.__aenter__.return_value = mock_db
        mock_ctx.__aexit__.return_value = None

        with patch.object(rag_service, "_index_built", True), \
             patch.object(rag_service, "_chunks_data", chunks), \
             patch.object(rag_service._answer_cache, "get", return_value=None), \
             patch.object(rag_service._bm25, "query", return_value=[0, 1, 2]), \
             patch.object(rag_service._faiss, "query", return_value=(
                 [0, 1, 2], [0.8, 0.75, 0.7],
             )), \
             patch.object(rag_service, "_stream_llm", return_value=fake_llm_stream) as mock_stream, \
             patch.object(rag_service._answer_cache, "set"), \
             patch("app.services.rag_service.async_session", return_value=mock_ctx):
            result = await _collect(rag_service.query("景区问题", scenic_area_id="area-1"))

        assert result == "回答"
        mock_stream.assert_called_once()


# ── _stream_llm_general tests ───────────────────────────────────────────


class TestStreamLlmGeneral:
    @pytest.mark.asyncio
    async def test_stream_llm_general_basic(self, mock_settings):
        """Mock httpx SSE stream → tokens yielded."""
        sse_lines = [
            'data: {"choices":[{"delta":{"content":"你好"}}]}',
            'data: {"choices":[{"delta":{"content":"，世界"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm_general(
                "你好", area_name="测试区", assistant_name="助手"
            ))

        assert result == "你好，世界"

    @pytest.mark.asyncio
    async def test_stream_llm_general_with_history(self, mock_settings):
        """History messages are included in the payload."""
        history = [
            {"role": "user", "content": "之前的问题"},
            {"role": "assistant", "content": "之前的回答"},
        ]
        sse_lines = [
            'data: {"choices":[{"delta":{"content":"回复"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(
                rag_service._stream_llm_general("新问题", history=history)
            )

        assert result == "回复"

    @pytest.mark.asyncio
    async def test_stream_llm_general_json_error(self, mock_settings):
        """A line that fails JSON decode is skipped gracefully."""
        sse_lines = [
            'data: {"choices":[{"delta":{"content":"第一"}}]}',
            "data: {invalid json!!!}",
            'data: {"choices":[{"delta":{"content":"第二"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm_general("测试"))

        assert result == "第一第二"

    @pytest.mark.asyncio
    async def test_stream_llm_general_non_data_lines(self, mock_settings):
        """Lines not starting with 'data: ' are skipped."""
        sse_lines = [
            "event: ping",
            "",
            'data: {"choices":[{"delta":{"content":"有效"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm_general("测试"))

        assert result == "有效"


# ── _stream_llm tests ───────────────────────────────────────────────────


class TestStreamLlm:
    @pytest.mark.asyncio
    async def test_stream_llm_success(self, mock_settings):
        """Mock httpx SSE stream → tokens yielded from _stream_llm."""
        sse_lines = [
            'data: {"choices":[{"delta":{"content":"参考资料"}}]}',
            'data: {"choices":[{"delta":{"content":"显示"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm("基于资料回答"))

        assert result == "参考资料显示"

    @pytest.mark.asyncio
    async def test_stream_llm_json_error(self, mock_settings):
        """A line that fails JSON decode in _stream_llm is skipped gracefully."""
        sse_lines = [
            'data: {"choices":[{"delta":{"content":"A"}}]}',
            "data: broken-json",
            'data: {"choices":[{"delta":{"content":"B"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm("问"))

        assert result == "AB"

    @pytest.mark.asyncio
    async def test_stream_llm_missing_content(self, mock_settings):
        """Delta without 'content' key → empty string, nothing yielded."""
        sse_lines = [
            'data: {"choices":[{"delta":{}}]}',
            'data: {"choices":[{"delta":{"content":"X"}}]}',
            "data: [DONE]",
        ]
        client_ctx = _make_stream_mock(sse_lines)

        with patch("httpx.AsyncClient", return_value=client_ctx):
            result = await _collect(rag_service._stream_llm("问"))

        assert result == "X"
