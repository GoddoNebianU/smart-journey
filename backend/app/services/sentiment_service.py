from __future__ import annotations

import json

import httpx
from loguru import logger

from app.config import settings
from app.database import async_session
from app.models import InteractionLog


SENTIMENT_PROMPT = "判断以下游客消息的情感倾向，只回复一个词：positive、neutral 或 negative。\n\n游客消息：{content}"
VALID_LABELS = {"positive", "neutral", "negative"}


async def analyze_sentiment(log_id: str, content: str) -> None:
    try:
        label = await _call_llm(content)
        if label not in VALID_LABELS:
            label = "neutral"

        logger.debug(f"情感分类结果: log_id={log_id}, sentiment={label}")

        async with async_session() as db:
            from sqlalchemy import select, update
            stmt = update(InteractionLog).where(InteractionLog.id == log_id).values(sentiment=label)
            await db.execute(stmt)
            await db.commit()
    except Exception:
        logger.exception(f"情感分析异常: log_id={log_id}")


def fire_and_forget(log_id: str, content: str) -> None:
    import asyncio
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_safe_analyze(log_id, content))
    except RuntimeError:
        pass


async def _safe_analyze(log_id: str, content: str) -> None:
    try:
        await analyze_sentiment(log_id, content)
    except Exception:
        logger.exception(f"情感分析异常: log_id={log_id}")


async def _call_llm(content: str) -> str:
    url = f"{settings.siliconflow_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.siliconflow_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "user", "content": SENTIMENT_PROMPT.format(content=content)}
        ],
        "temperature": 0,
        "max_tokens": 10,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    text = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip().lower()
    for label in VALID_LABELS:
        if label in text:
            return label
    return "neutral"
