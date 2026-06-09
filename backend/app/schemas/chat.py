from pydantic import BaseModel


class ChatMessageIn(BaseModel):
    type: str
    content: str | None = None
    data: str | None = None
    duration: float | None = None


class MessageOut(BaseModel):
    type: str = "message"
    full_text: str
    audio_url: str | None = None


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
