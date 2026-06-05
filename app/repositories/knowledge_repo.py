from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import KnowledgeChunk, KnowledgeDocument


class KnowledgeRepository:
    @staticmethod
    async def list_documents(session: AsyncSession) -> list[KnowledgeDocument]:
        stmt = select(KnowledgeDocument).order_by(KnowledgeDocument.uploaded_at.desc())
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def create_document(
        session: AsyncSession,
        title: str,
        file_path: str,
        file_type: str,
    ) -> KnowledgeDocument:
        doc = KnowledgeDocument(
            title=title,
            file_path=file_path,
            file_type=file_type,
            chunk_count=0,
        )
        session.add(doc)
        await session.commit()
        await session.refresh(doc)
        return doc

    @staticmethod
    async def delete_document(session: AsyncSession, doc_id: int) -> bool:
        await session.execute(
            delete(KnowledgeChunk).where(KnowledgeChunk.doc_id == doc_id)
        )
        await session.execute(
            delete(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        )
        await session.commit()
        return True
