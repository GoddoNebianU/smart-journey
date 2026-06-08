from sqlalchemy import Boolean, Float, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AvatarConfig(Base):
    __tablename__ = "avatar_configs"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    name: Mapped[str | None] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    voice_id: Mapped[str | None] = mapped_column(Text)
    voice_speed: Mapped[float] = mapped_column(Float, default=1.0, server_default="1.0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="avatar_configs")  # noqa: F821
