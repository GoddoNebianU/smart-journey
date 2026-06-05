from datetime import datetime

from pydantic import BaseModel


class ChatMessageIn(BaseModel):
    type: str = "text"
    content: str
    format: str | None = None
    is_final: bool = True


class ChatMessageOut(BaseModel):
    type: str
    content: str
    session_id: str
    is_final: bool = True


class ChatDoneOut(BaseModel):
    type: str = "done"
    full_text: str
    sources: list[str]
    response_ms: int
