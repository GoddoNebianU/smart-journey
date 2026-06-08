from sqlalchemy import Boolean, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Attraction(Base):
    __tablename__ = "attractions"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[str | None] = mapped_column(Text)
    parameters: Mapped[str | None] = mapped_column(Text)
    function: Mapped[str | None] = mapped_column(Text)
    culture: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    highlights: Mapped[str | None] = mapped_column(Text)
    show_info: Mapped[str | None] = mapped_column(Text)
    remarks: Mapped[str | None] = mapped_column(Text)
    tags: Mapped[str | None] = mapped_column(Text)
    sort_order: Mapped[int | None] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="attractions")  # noqa: F821
    route_associations: Mapped[list["RouteAttraction"]] = relationship(back_populates="attraction")  # noqa: F821
