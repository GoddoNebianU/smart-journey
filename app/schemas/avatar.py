from pydantic import BaseModel


class AvatarConfigOut(BaseModel):
    id: int
    name: str
    avatar_url: str | None
    voice_id: str | None
    is_active: bool
