from sqlalchemy import Boolean, Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[str | None] = mapped_column(Text)
    duration_hours: Mapped[float | None] = mapped_column(Float)
    description: Mapped[str | None] = mapped_column(Text)
    key_points: Mapped[str | None] = mapped_column(Text)
    sort_order: Mapped[int | None] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="routes")  # noqa: F821
    attractions: Mapped[list["RouteAttraction"]] = relationship(back_populates="route")  # noqa: F821


class RouteAttraction(Base):
    __tablename__ = "route_attractions"

    route_id: Mapped[str] = mapped_column(Text, ForeignKey("routes.id"), primary_key=True)
    attraction_id: Mapped[str] = mapped_column(Text, ForeignKey("attractions.id"), primary_key=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)

    route: Mapped["Route"] = relationship(back_populates="attractions")
    attraction: Mapped["Attraction"] = relationship(back_populates="route_associations")  # noqa: F821
