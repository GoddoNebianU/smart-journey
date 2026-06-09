from __future__ import annotations

from collections.abc import AsyncIterator

import httpx
from loguru import logger

from app.config import settings
from app.core.cache import AnswerCache
from app.core.rag.bm25_index import BM25Index
from app.core.rag.faiss_index import FaissIndex
from app.core.rag.prompt import SYSTEM_PROMPT, build_general_prompt, build_user_prompt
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
        logger.info(f"RAG 索引构建完成: chunk 数量=0")
        return

    texts = [c["content"] for c in _chunks_data]
    _bm25.build(texts)
    await _faiss.build(texts)
    _index_built = True
    logger.info(f"RAG 索引构建完成: chunk 数量={len(_chunks_data)}")


async def query(
    question: str,
    history: list[dict] | None = None,
    scenic_area_id: str | None = None,
) -> AsyncIterator[str]:
    area_name = "景区"
    assistant_name = "导览助手"
    if scenic_area_id:
        async with async_session() as db:
            from sqlalchemy import select
            from app.models import ScenicArea, AvatarConfig
            area_result = await db.execute(select(ScenicArea).where(ScenicArea.id == scenic_area_id))
            area = area_result.scalar_one_or_none()
            if area:
                area_name = area.name
            avatar_result = await db.execute(
                select(AvatarConfig).where(AvatarConfig.scenic_area_id == scenic_area_id, AvatarConfig.is_active == True).limit(1)
            )
            avatar = avatar_result.scalar_one_or_none()
            if avatar and avatar.name:
                assistant_name = avatar.name

    cached = _answer_cache.get(question)
    if cached is not None:
        logger.debug(f"RAG 缓存命中: question='{question[:50]}'")
        yield cached
        return

    if not _index_built or not _chunks_data:
        yield FALLBACK_NO_KB
        return

    bm25_ids = _bm25.query(question, top_k=TOP_K)
    faiss_ids, faiss_scores = await _faiss.query(question, top_k=TOP_K)

    if not faiss_ids or faiss_scores[0] < RELEVANCE_THRESHOLD:
        logger.info(f"RAG 检索无命中，降级为通用对话: question='{question[:50]}'")
        async for token in _stream_llm_general(question, history, area_name, assistant_name):
            yield token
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
        logger.info(f"RAG 检索无命中（候选过滤后），降级为通用对话: question='{question[:50]}'")
        async for token in _stream_llm_general(question, history, area_name, assistant_name):
            yield token
        return

    user_prompt = build_user_prompt(candidates, question, history)

    top_score = faiss_scores[0] if faiss_scores else 0.0
    logger.debug(f"RAG 检索命中: {len(candidates)} 条, 最高分={top_score:.3f}")

    full_text = ""
    try:
        async for token in _stream_llm(user_prompt):
            full_text += token
            yield token
    except Exception:
        if not full_text:
            logger.error(f"LLM 调用失败: question='{question[:50]}'")
            yield FALLBACK_ERROR
        return

    top_score = faiss_scores[0] if faiss_scores else 0.0
    _answer_cache.set(question, full_text, relevance=top_score)


async def _stream_llm_general(question: str, history: list[dict] | None = None, area_name: str = "景区", assistant_name: str = "导览助手") -> AsyncIterator[str]:
    messages = [{"role": "system", "content": build_general_prompt(area_name, assistant_name)}]
    if history:
        for msg in history:
            messages.append(msg)
    messages.append({"role": "user", "content": question})

    url = f"{settings.siliconflow_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.siliconflow_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.llm_model,
        "messages": messages,
        "temperature": 0.5,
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
