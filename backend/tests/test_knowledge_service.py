import os
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.models import DocChunk, KnowledgeDoc, ScenicArea
from app.services import knowledge_service


@pytest_asyncio.fixture
async def seeded_docs(db):
    area = ScenicArea(id="ks-area", name="知识测试景区")
    db.add(area)
    await db.flush()

    doc1 = KnowledgeDoc(
        id="doc-1",
        scenic_area_id="ks-area",
        filename="guide.txt",
        file_type="txt",
        file_path="/tmp/fake_guide.txt",
        file_size=100,
        status="completed",
        chunk_count=2,
    )
    doc2 = KnowledgeDoc(
        id="doc-2",
        scenic_area_id="ks-area",
        filename="intro.pdf",
        file_type="pdf",
        file_path="/tmp/fake_intro.pdf",
        file_size=200,
        status="processing",
        chunk_count=0,
    )
    db.add_all([doc1, doc2])
    await db.flush()

    c1 = DocChunk(id="chunk-1", doc_id="doc-1", chunk_index=0, content="灵山大佛高88米")
    c2 = DocChunk(id="chunk-2", doc_id="doc-1", chunk_index=1, content="梵宫是艺术殿堂")
    db.add_all([c1, c2])
    await db.commit()
    return [doc1, doc2]


class TestListDocs:
    @pytest.mark.asyncio
    async def test_returns_seeded_docs(self, db, seeded_docs):
        result = await knowledge_service.list_docs(db, "ks-area")
        assert len(result.docs) == 2
        filenames = [d.filename for d in result.docs]
        assert "guide.txt" in filenames
        assert "intro.pdf" in filenames


class TestDeleteDoc:
    @pytest.mark.asyncio
    async def test_deletes_doc_and_chunks(self, db, seeded_docs):
        result = await knowledge_service.delete_doc(db, "doc-1")
        assert result is True

        doc_check = await db.execute(
            select(KnowledgeDoc).where(KnowledgeDoc.id == "doc-1")
        )
        assert doc_check.scalar_one_or_none() is None

        chunk_check = await db.execute(
            select(DocChunk).where(DocChunk.doc_id == "doc-1")
        )
        assert chunk_check.scalars().all() == []

    @pytest.mark.asyncio
    async def test_nonexistent_doc(self, db):
        result = await knowledge_service.delete_doc(db, "no-doc")
        assert result is False
