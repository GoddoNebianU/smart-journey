from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.repositories.knowledge_repo import KnowledgeRepository
from app.utils.logging import logger


class KnowledgeService:
    def __init__(self, session: AsyncSession | None = None):
        self._session = session
        self._repo = KnowledgeRepository()

    async def _get_session(self) -> AsyncSession:
        if self._session is not None:
            return self._session
        from app.utils.database import async_session_factory
        return async_session_factory()

    async def list_documents(self) -> list[dict]:
        try:
            session = await self._get_session()
            async with session if self._session is None else session:
                docs = await self._repo.list_documents(session)
                return [
                    {
                        "id": d.id,
                        "title": d.title,
                        "file_type": d.file_type,
                        "chunk_count": d.chunk_count,
                        "uploaded_at": d.uploaded_at.isoformat()
                        if d.uploaded_at
                        else None,
                        "status": "ready" if d.chunk_count > 0 else "pending",
                    }
                    for d in docs
                ]
        except Exception:
            return []

    async def upload_document(self, file: UploadFile) -> dict:
        raw_path = Path(settings.DATA_RAW_PATH)
        raw_path.mkdir(parents=True, exist_ok=True)

        file_path = raw_path / (file.filename or "untitled")
        content = await file.read()
        file_path.write_bytes(content)

        try:
            session = await self._get_session()
            async with session if self._session is None else session:
                doc = await self._repo.create_document(
                    session,
                    title=file.filename or "untitled",
                    file_path=str(file_path),
                    file_type=(file.filename or "").rsplit(".", 1)[-1].lower(),
                )
                new_id = doc.id
        except Exception as exc:
            logger.warning(f"Failed to create document record: {exc}")
            new_id = 0

        return {"id": new_id}

    async def delete_document(self, doc_id: int) -> bool:
        try:
            session = await self._get_session()
            async with session if self._session is None else session:
                return await self._repo.delete_document(session, doc_id)
        except Exception:
            return False
