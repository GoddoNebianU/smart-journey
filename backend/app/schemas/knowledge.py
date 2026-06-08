from pydantic import BaseModel


class KnowledgeDocItem(BaseModel):
    id: str
    filename: str
    file_type: str
    chunk_count: int
    status: str
    uploaded_at: str


class KnowledgeListResponse(BaseModel):
    docs: list[KnowledgeDocItem]
