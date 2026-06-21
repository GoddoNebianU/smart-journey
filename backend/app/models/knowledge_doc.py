from datetime import datetime

from sqlalchemy import ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class KnowledgeDoc(Base):
    __tablename__ = "knowledge_docs"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    scenic_area_id: Mapped[str] = mapped_column(Text, ForeignKey("scenic_areas.id"), nullable=False)
    filename: Mapped[str] = mapped_column(Text, nullable=False)
    file_type: Mapped[str] = mapped_column(Text, nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    file_size: Mapped[int | None] = mapped_column(Integer)
    chunk_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    status: Mapped[str] = mapped_column(Text, default="pending", server_default="pending")
    uploaded_at: Mapped[datetime] = mapped_column(default=func.now())

    scenic_area: Mapped["ScenicArea"] = relationship(back_populates="knowledge_docs")  # noqa: F821
    chunks: Mapped[list["DocChunk"]] = relationship(back_populates="doc", cascade="all, delete-orphan")


class DocChunk(Base):
    __tablename__ = "doc_chunks"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    doc_id: Mapped[str] = mapped_column(Text, ForeignKey("knowledge_docs.id"), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # 全局索引策略下检索通过 _chunks_data 列表位置定位，此列保留用于 schema 兼容，
    # 不再被写入（每文档独立索引已废弃）
    faiss_id: Mapped[int | None] = mapped_column(Integer)

    doc: Mapped["KnowledgeDoc"] = relationship(back_populates="chunks")
