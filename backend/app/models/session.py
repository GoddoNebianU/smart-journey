from datetime import datetime

from sqlalchemy import ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    message_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    started_at: Mapped[datetime] = mapped_column(default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column()

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="sessions")  # noqa: F821
    interaction_logs: Mapped[list["InteractionLog"]] = relationship(back_populates="session")  # noqa: F821
