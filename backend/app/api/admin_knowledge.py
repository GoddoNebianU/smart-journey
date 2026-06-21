import os
import uuid

from anyio.to_thread import run_sync
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin_auth import verify_api_key
from app.config import settings
from app.database import get_db
from app.models.knowledge_doc import KnowledgeDoc
from app.schemas.knowledge import KnowledgeDocItem, KnowledgeListResponse

router = APIRouter(prefix="/api/admin", tags=["knowledge"], dependencies=[Depends(verify_api_key)])

ALLOWED_EXTENSIONS = {".docx", ".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 50 * 1024 * 1024


def _write_file_sync(file_path: str, content: bytes) -> None:
    with open(file_path, "wb") as f:
        f.write(content)


def _remove_file_sync(file_path: str) -> None:
    os.remove(file_path)


@router.get("/knowledge", response_model=KnowledgeListResponse)
async def list_knowledge(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(KnowledgeDoc)
        .where(KnowledgeDoc.scenic_area_id == scenic_area_id)
        .order_by(KnowledgeDoc.uploaded_at.desc())
    )
    result = await db.execute(stmt)
    docs = result.scalars().all()

    items = [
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
    return KnowledgeListResponse(docs=items)


@router.post("/knowledge")
async def upload_knowledge(
    file: UploadFile = File(...),
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail={"error": {"code": "NO_FILENAME", "message": "文件名不能为空"}})

    _, ext = os.path.splitext(file.filename.lower())
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail={"error": {"code": "INVALID_FILE_TYPE", "message": f"不支持的文件类型: {ext}"}},
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail={"error": {"code": "FILE_TOO_LARGE", "message": "文件大小超过 50MB 限制"}})

    doc_id = str(uuid.uuid4())
    upload_dir = os.path.join(settings.data_dir, "knowledge")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{doc_id}{ext}")

    await run_sync(_write_file_sync, file_path, content)

    doc = KnowledgeDoc(
        id=doc_id,
        scenic_area_id=scenic_area_id,
        filename=file.filename,
        file_type=ext.lstrip("."),
        file_path=file_path,
        file_size=len(content),
        chunk_count=0,
        status="pending",
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    return {
        "id": doc.id,
        "filename": doc.filename,
        "file_type": doc.file_type,
        "status": doc.status,
    }


@router.delete("/knowledge/{doc_id}")
async def delete_knowledge(
    doc_id: str,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(KnowledgeDoc).where(
        KnowledgeDoc.id == doc_id,
        KnowledgeDoc.scenic_area_id == scenic_area_id,
    )
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()

    if doc is None:
        raise HTTPException(status_code=404, detail={"error": {"code": "DOCUMENT_NOT_FOUND", "message": "文档不存在"}})

    file_path = doc.file_path
    await db.delete(doc)
    await db.commit()

    if file_path and os.path.exists(file_path):
        await run_sync(_remove_file_sync, file_path)

    return {"status": "ok"}
