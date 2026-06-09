from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np
import pytest

from app.core.rag.faiss_index import FaissIndex

_DIM = 8


def _fake_embedding_response(texts):
    embeddings = []
    for i, _ in enumerate(texts):
        vec = np.zeros(_DIM, dtype="float32")
        vec[0] = 1.0
        vec[i % _DIM] = 0.5
        embeddings.append({"embedding": vec.tolist(), "index": i})
    return {"data": embeddings}


@pytest.fixture
def mock_embed():
    with patch("app.core.rag.faiss_index.httpx.AsyncClient") as mock_client_cls:
        instance = AsyncMock()
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=instance)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        async def _post(url, **kwargs):
            texts = kwargs.get("json", {}).get("input", [])
            resp = MagicMock()
            resp.json.return_value = _fake_embedding_response(texts)
            resp.raise_for_status = lambda: None
            return resp

        instance.post = _post
        yield instance


class TestFaissIndex:
    @pytest.mark.asyncio
    async def test_build_and_query(self, mock_embed):
        idx = FaissIndex()
        texts = ["灵山大佛", "梵宫", "九龙灌浴"]
        await idx.build(texts)
        assert idx._index is not None

        indices, scores = await idx.query("大佛")
        assert len(indices) > 0
        assert len(scores) > 0
        assert len(indices) == len(scores)

    @pytest.mark.asyncio
    async def test_build_empty(self, mock_embed):
        idx = FaissIndex()
        await idx.build([])
        assert idx._index is None

    @pytest.mark.asyncio
    async def test_query_without_build(self, mock_embed):
        idx = FaissIndex()
        indices, scores = await idx.query("test")
        assert indices == []
        assert scores == []

    @pytest.mark.asyncio
    async def test_save_and_load(self, mock_embed, tmp_path):
        idx = FaissIndex()
        await idx.build(["hello world", "test text"])
        path = str(tmp_path / "test.index")
        idx.save(path)

        idx2 = FaissIndex()
        loaded = idx2.load(path)
        assert loaded is True
        assert idx2._index is not None

        indices, scores = await idx2.query("hello")
        assert len(indices) > 0

    @pytest.mark.asyncio
    async def test_load_nonexistent(self, mock_embed, tmp_path):
        idx = FaissIndex()
        loaded = idx.load(str(tmp_path / "nope.index"))
        assert loaded is False

    @pytest.mark.asyncio
    async def test_save_without_build(self, mock_embed, tmp_path):
        idx = FaissIndex()
        path = str(tmp_path / "empty.index")
        idx.save(path)
        import os
        assert not os.path.exists(path)
