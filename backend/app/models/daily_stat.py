from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DailyStat(Base):
    __tablename__ = "daily_stats"
    __table_args__ = (UniqueConstraint("scenic_area_id", "date"),)

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    total_sessions: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    total_messages: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    positive_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    negative_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    top_keywords: Mapped[str | None] = mapped_column(Text)

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="daily_stats")  # noqa: F821
