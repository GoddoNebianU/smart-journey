from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import get_knowledge_service
from app.services.knowledge_service import KnowledgeService

router = APIRouter()


@router.get("/documents")
async def list_documents(
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.list_documents()


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.upload_document(file)


@router.delete("/documents/{doc_id}")
async def delete_document(
    doc_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    ok = await service.delete_document(doc_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"ok": True}
