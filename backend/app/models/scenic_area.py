from datetime import datetime

from sqlalchemy import Boolean, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ScenicArea(Base):
    __tablename__ = "scenic_areas"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(Text)
    level: Mapped[str | None] = mapped_column(Text)
    open_hours: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[datetime] = mapped_column(default=func.now())

    attractions: Mapped[list["Attraction"]] = relationship(back_populates="scenic_area")  # noqa: F821
    routes: Mapped[list["Route"]] = relationship(back_populates="scenic_area")  # noqa: F821
    knowledge_docs: Mapped[list["KnowledgeDoc"]] = relationship(back_populates="scenic_area")  # noqa: F821
    avatar_configs: Mapped[list["AvatarConfig"]] = relationship(back_populates="scenic_area")  # noqa: F821
    sessions: Mapped[list["Session"]] = relationship(back_populates="scenic_area")  # noqa: F821
    daily_stats: Mapped[list["DailyStat"]] = relationship(back_populates="scenic_area")  # noqa: F821
