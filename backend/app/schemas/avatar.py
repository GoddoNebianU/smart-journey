from pydantic import BaseModel


class AvatarConfigUpdate(BaseModel):
    name: str | None = None
    voice_id: str | None = None
    voice_speed: float | None = None
    is_active: bool | None = None


class AvatarConfigResponse(BaseModel):
    id: str
    name: str | None = None
    avatar_url: str | None = None
    voice_id: str | None = None
    voice_speed: float = 1.0
    is_active: bool = True
