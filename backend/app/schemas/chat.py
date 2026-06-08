from pydantic import BaseModel


class ChatMessageIn(BaseModel):
    type: str
    content: str | None = None
    data: str | None = None
    duration: float | None = None


class TextDeltaOut(BaseModel):
    type: str = "text_delta"
    content: str
    index: int


class TextDoneOut(BaseModel):
    type: str = "text_done"
    full_text: str


class AudioOut(BaseModel):
    type: str = "audio"
    data: str
    index: int
    is_final: bool = False


class VideoFrameOut(BaseModel):
    type: str = "video_frame"
    data: str
    timestamp: float
    is_final: bool = False


class ErrorOut(BaseModel):
    type: str = "error"
    code: str
    message: str


class SystemOut(BaseModel):
    type: str = "system"
    message: str


class ConnectedOut(BaseModel):
    type: str = "connected"
    capabilities: dict


class PongOut(BaseModel):
    type: str = "pong"
