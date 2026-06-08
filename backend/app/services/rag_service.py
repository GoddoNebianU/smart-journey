from __future__ import annotations

from collections.abc import AsyncIterator

import httpx

from app.config import settings
from app.core.cache import AnswerCache
from app.core.rag.bm25_index import BM25Index
from app.core.rag.faiss_index import FaissIndex
from app.core.rag.prompt import SYSTEM_PROMPT, build_user_prompt
from app.database import async_session
from app.models import DocChunk, KnowledgeDoc

_answer_cache = AnswerCache()
_bm25 = BM25Index()
_faiss = FaissIndex()

_chunks_data: list[dict] = []
_index_built = False

FALLBACK_NO_KB = "系统正在初始化知识库，请稍后再试。"
FALLBACK_LOW_REL = "抱歉，我暂时无法回答这个问题，建议咨询景区服务台。"
FALLBACK_ERROR = "抱歉，回复生成较慢，请重试。"
RRF_K = 60
TOP_K = 50
TOP_CANDIDATES = 10
RELEVANCE_THRESHOLD = 0.5
FILTER_THRESHOLD = 0.3
MAX_CONTEXT_CHUNKS = 5


async def build_index() -> None:
    global _chunks_data, _index_built

    async with async_session() as db:
        from sqlalchemy import select
        result = await db.execute(
            select(DocChunk, KnowledgeDoc.filename)
            .join(KnowledgeDoc, DocChunk.doc_id == KnowledgeDoc.id)
            .order_by(DocChunk.id)
        )
        rows = result.all()

    _chunks_data = [
        {
            "content": chunk.content,
            "source_doc_id": chunk.doc_id,
            "chunk_index": chunk.chunk_index,
            "source_filename": filename,
            "faiss_id": chunk.faiss_id,
        }
        for chunk, filename in rows
    ]

    if not _chunks_data:
        _index_built = True
        return

    texts = [c["content"] for c in _chunks_data]
    _bm25.build(texts)
    await _faiss.build(texts)
    _index_built = True


async def query(
    question: str,
    history: list[dict] | None = None,
) -> AsyncIterator[str]:
    cached = _answer_cache.get(question)
    if cached is not None:
        yield cached
        return

    if not _index_built or not _chunks_data:
        yield FALLBACK_NO_KB
        return

    bm25_ids = _bm25.query(question, top_k=TOP_K)
    faiss_ids, faiss_scores = await _faiss.query(question, top_k=TOP_K)

    if not faiss_ids or faiss_scores[0] < RELEVANCE_THRESHOLD:
        yield FALLBACK_LOW_REL
        return

    rrf_scores: dict[int, float] = {}
    for rank, idx in enumerate(bm25_ids):
        rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (RRF_K + rank + 1)
    for rank, idx in enumerate(faiss_ids):
        rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (RRF_K + rank + 1)

    sorted_ids = sorted(rrf_scores, key=lambda k: rrf_scores[k], reverse=True)[:TOP_CANDIDATES]

    faiss_score_map = dict(zip(faiss_ids, faiss_scores))
    candidates = []
    for idx in sorted_ids:
        score = faiss_score_map.get(idx, 0.0)
        if score >= FILTER_THRESHOLD and idx < len(_chunks_data):
            candidates.append(_chunks_data[idx])
        if len(candidates) >= MAX_CONTEXT_CHUNKS:
            break

    if not candidates:
        yield FALLBACK_LOW_REL
        return

    user_prompt = build_user_prompt(candidates, question, history)

    full_text = ""
    try:
        async for token in _stream_llm(user_prompt):
            full_text += token
            yield token
    except Exception:
        if not full_text:
            yield FALLBACK_ERROR
        return

    top_score = faiss_scores[0] if faiss_scores else 0.0
    _answer_cache.set(question, full_text, relevance=top_score)


async def _stream_llm(user_prompt: str) -> AsyncIterator[str]:
    url = f"{settings.siliconflow_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.siliconflow_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": settings.llm_temperature,
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        async with client.stream("POST", url, headers=headers, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    break
                import json
                try:
                    chunk = json.loads(data_str)
                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        yield content
                except json.JSONDecodeError:
                    continue
