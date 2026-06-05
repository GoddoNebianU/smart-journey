from __future__ import annotations

from openai import AsyncOpenAI

from app.config import settings
from app.utils.logging import logger
from app.core.rag.constants import _SYSTEM_PROMPT


class Generator:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
        )

    async def stream_generate(
        self,
        query: str,
        context: list[dict],
        history: list[dict] | None = None,
    ):
        context_block = "\n\n".join(
            f"【参考资料{i + 1}】{c.get('text', '')}" for i, c in enumerate(context)
        )
        messages: list[dict] = [
            {"role": "system", "content": _SYSTEM_PROMPT},
        ]
        if history:
            messages.extend(history)
        messages.append({
            "role": "user",
            "content": f"参考资料：\n{context_block}\n\n游客问题：{query}",
        })
        try:
            stream = await self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta is not None:
                    yield delta
        except Exception as exc:
            logger.error(f"LLM generation failed: {exc}")
            yield f"[生成回复时出错：{exc}]"
