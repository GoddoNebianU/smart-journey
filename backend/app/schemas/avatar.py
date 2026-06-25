from pydantic import BaseModel


class AvatarConfigUpdate(BaseModel):
    name: str | None = None
    avatar_id: str | None = None
    voice_id: str | None = None
    voice_speed: float | None = None
    is_active: bool | None = None


class AvatarConfigResponse(BaseModel):
    id: str
    name: str | None = None
    avatar_id: str | None = None
    voice_id: str | None = None
    voice_speed: float = 1.0
    is_active: bool = True


class AvatarInfo(BaseModel):
    """可用形象信息（对应 data/avatars/ 下的一个形象目录）。"""

    avatar_id: str
    name: str


class AvatarListResponse(BaseModel):
    """形象列表响应。"""

    avatars: list[AvatarInfo]
