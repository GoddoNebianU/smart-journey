import asyncio
from typing import AsyncGenerator

from app.config import settings
from app.core.avatar import AvatarEngine
from app.core.rag import Generator, Reranker, Retriever
from app.core.voice import ASRService, TTSService
from app.models.models import InteractionLog
from app.utils.database import async_session_factory
from app.utils.logging import logger


class ChatService:
    def __init__(
        self,
        retriever: Retriever | None,
        generator: Generator,
        reranker: Reranker,
        asr: ASRService,
        tts: TTSService,
        avatar: AvatarEngine,
    ):
        self.retriever = retriever
        self.generator = generator
        self.reranker = reranker
        self.asr = asr
        self.tts = tts
        self.avatar = avatar
        self.avatar_enabled = settings.AVATAR_ENABLED

    async def handle_message(
        self, session_id: str, user_text: str, input_type: str = "text"
    ) -> AsyncGenerator[str, None]:
        context: list[dict] = []
        if self.retriever:
            try:
                results = self.retriever.hybrid_search(user_text, top_k=10)
                context = self.reranker.rerank(user_text, results, top_k=5)
            except Exception:
                logger.warning(f"RAG retrieval failed for query: {user_text[:50]}")
                context = []

        try:
            async for chunk in self.generator.stream_generate(user_text, context):
                yield chunk
        except NotImplementedError:
            yield f"收到您的问题：「{user_text}」，知识库检索服务正在建设中，请稍后再试。"

        asyncio.create_task(
            self._log_interaction(session_id, user_text, input_type, context)
        )

    async def _log_interaction(
        self,
        session_id: str,
        input_text: str,
        input_type: str,
        context: list[dict],
    ) -> None:
        try:
            async with async_session_factory() as session:
                log = InteractionLog(
                    session_id=session_id,
                    input_type=input_type,
                    input_text=input_text,
                    knowledge_ids=[c.get("id") for c in context if "id" in c],
                )
                session.add(log)
                await session.commit()
        except Exception as exc:
            logger.warning(f"Failed to log interaction: {exc}")
