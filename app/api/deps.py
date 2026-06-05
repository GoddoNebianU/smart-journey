from __future__ import annotations

from typing import Annotated, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.avatar import AvatarEngine
from app.core.rag import Generator, Reranker, Retriever
from app.core.voice import ASRService, TTSService
from app.services.chat_service import ChatService
from app.services.route_service import RouteService
from app.services.knowledge_service import KnowledgeService
from app.services.dashboard_service import DashboardService
from app.utils.database import async_session_factory

_avatar_engine: AvatarEngine | None = None
_retriever: Retriever | None = None


async def get_avatar_engine() -> AvatarEngine:
    global _avatar_engine
    if _avatar_engine is None:
        _avatar_engine = AvatarEngine()
    return _avatar_engine


async def get_retriever() -> Retriever | None:
    global _retriever
    if _retriever is None:
        try:
            _retriever = Retriever()
            _retriever.load_index()
        except Exception:
            return None
    return _retriever


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


def get_chat_service(
    retriever: Retriever | None = Depends(get_retriever),
    avatar: AvatarEngine = Depends(get_avatar_engine),
) -> ChatService:
    return ChatService(
        retriever=retriever,
        generator=Generator(),
        reranker=Reranker(),
        asr=ASRService(),
        tts=TTSService(),
        avatar=avatar,
    )


def get_route_service() -> RouteService:
    return RouteService()


def get_knowledge_service() -> KnowledgeService:
    return KnowledgeService()


def get_dashboard_service(
    session: AsyncSession = Depends(get_session),
) -> DashboardService:
    return DashboardService(session=session)


DbSession = Annotated[AsyncSession, Depends(get_session)]
