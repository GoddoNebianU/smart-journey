from __future__ import annotations

import os
import uuid

from anyio.to_thread import run_sync
from loguru import logger
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.rag.chunker import chunk_text
from app.models import DocChunk, KnowledgeDoc
from app.schemas.knowledge import KnowledgeDocItem, KnowledgeListResponse


def _parse_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def _parse_docx(file_path: str) -> str:
    from docx import Document
    doc = Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def _parse_pdf(file_path: str) -> str:
    import pdfplumber
    texts: list[str] = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                texts.append(text)
    return "\n".join(texts)


def _extract_text(file_path: str, file_type: str) -> str:
    if file_type == "txt":
        return _parse_txt(file_path)
    if file_type == "docx":
        return _parse_docx(file_path)
    if file_type == "pdf":
        return _parse_pdf(file_path)
    return _parse_txt(file_path)


def _get_file_type(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    return ext if ext in ("txt", "docx", "pdf") else "txt"


def _write_file_sync(file_path: str, file_data: bytes) -> None:
    with open(file_path, "wb") as f:
        f.write(file_data)


def _remove_file_sync(file_path: str) -> None:
    os.remove(file_path)


async def upload(
    db: AsyncSession,
    scenic_area_id: str,
    filename: str,
    file_data: bytes,
) -> KnowledgeDoc:
    file_type = _get_file_type(filename)
    doc_id = str(uuid.uuid4())

    upload_dir = os.path.join(settings.data_dir, "uploads", scenic_area_id)
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{doc_id}_{filename}")
    await run_sync(_write_file_sync, file_path, file_data)

    logger.info(f"文档上传: filename={filename}, size={len(file_data)}, scenic_area_id={scenic_area_id}")

    doc = KnowledgeDoc(
        id=doc_id,
        scenic_area_id=scenic_area_id,
        filename=filename,
        file_type=file_type,
        file_path=file_path,
        file_size=len(file_data),
        status="processing",
        chunk_count=0,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    try:
        text = await run_sync(_extract_text, file_path, file_type)
        chunks_data = chunk_text(text, doc_id, filename)

        if not chunks_data:
            doc.status = "completed"
            doc.chunk_count = 0
            await db.commit()
            return doc

        chunk_objects = []
        for i, c in enumerate(chunks_data):
            chunk_obj = DocChunk(
                id=str(uuid.uuid4()),
                doc_id=doc_id,
                chunk_index=i,
                content=c["content"],
            )
            chunk_objects.append(chunk_obj)

        db.add_all(chunk_objects)
        await db.commit()

        logger.info(f"文档分块完成: doc_id={doc_id}, chunk 数量={len(chunks_data)}")

        doc.status = "completed"
        doc.chunk_count = len(chunks_data)
        await db.commit()

    except Exception:
        doc.status = "error"
        await db.commit()
        return doc

    # 上传成功后重建全局索引，使新文档立即可被检索（无需重启）。
    # 全局索引是检索的唯一真实来源，每文档独立索引已废弃。
    try:
        from app.services.rag_service import build_index
        await build_index()
        logger.info(f"全局索引已重建: doc_id={doc_id}")
    except Exception:
        logger.warning(f"全局索引重建失败（文档已入库，下次启动会重建）: doc_id={doc_id}")

    return doc


async def delete_doc(db: AsyncSession, doc_id: str) -> bool:
    stmt = select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id)
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()
    if doc is None:
        return False

    if doc.file_path and os.path.exists(doc.file_path):
        await run_sync(_remove_file_sync, doc.file_path)

    await db.execute(delete(DocChunk).where(DocChunk.doc_id == doc_id))
    await db.delete(doc)
    await db.commit()
    logger.info(f"文档删除: doc_id={doc_id}, filename={doc.filename}")

    # 删除文档后重建全局索引，使检索结果不再包含已删除的文档。
    # 全局索引是检索的唯一真实来源，不再维护每文档独立索引文件。
    try:
        from app.services.rag_service import build_index
        await build_index()
        logger.info(f"全局索引已重建（文档删除后）: doc_id={doc_id}")
    except Exception:
        logger.warning(f"全局索引重建失败（文档已删除，下次启动会重建）: doc_id={doc_id}")

    return True


async def list_docs(
    db: AsyncSession, scenic_area_id: str
) -> KnowledgeListResponse:
    stmt = (
        select(KnowledgeDoc)
        .where(KnowledgeDoc.scenic_area_id == scenic_area_id)
        .order_by(KnowledgeDoc.uploaded_at.desc())
    )
    result = await db.execute(stmt)
    docs = result.scalars().all()

    return KnowledgeListResponse(
        docs=[
            KnowledgeDocItem(
                id=d.id,
                filename=d.filename,
                file_type=d.file_type,
                chunk_count=d.chunk_count,
                status=d.status,
                uploaded_at=d.uploaded_at.isoformat() if d.uploaded_at else "",
            )
            for d in docs
        ]
    )
