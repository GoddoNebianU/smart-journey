from datetime import datetime

from pydantic import BaseModel


class KnowledgeDocumentOut(BaseModel):
    id: int
    title: str
    file_type: str
    chunk_count: int
    uploaded_at: datetime


class KnowledgeUploadOut(BaseModel):
    id: int
    title: str
    file_type: str
    chunk_count: int
    status: str
