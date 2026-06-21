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
        with patch("app.services.rag_service.build_index", new_callable=AsyncMock):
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
        with patch("app.services.rag_service.build_index", new_callable=AsyncMock):
            result = await knowledge_service.delete_doc(db, "no-doc")
        assert result is False

    @pytest.mark.asyncio
    async def test_delete_triggers_global_index_rebuild(self, db, tmp_path):
        """删除文档后应重建全局索引（而非清理每文档 faiss 文件）。"""
        area = ScenicArea(id="del-area", name="删除测试景区")
        db.add(area)
        await db.flush()

        doc = KnowledgeDoc(
            id="doc-rebuild",
            scenic_area_id="del-area",
            filename="guide.txt",
            file_type="txt",
            file_path="/tmp/nonexistent_guide.txt",
            file_size=0,
            status="completed",
            chunk_count=0,
        )
        db.add(doc)
        await db.commit()

        with patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_rebuild:
            result = await knowledge_service.delete_doc(db, "doc-rebuild")

        assert result is True
        mock_rebuild.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_delete_rebuild_failure_does_not_rollback(self, db, tmp_path):
        """全局索引重建失败时文档仍应被删除（下次启动会重建索引）。"""
        area = ScenicArea(id="del-area2", name="删除测试景区2")
        db.add(area)
        await db.flush()

        doc = KnowledgeDoc(
            id="doc-rebuild-fail",
            scenic_area_id="del-area2",
            filename="guide.txt",
            file_type="txt",
            file_path="/tmp/nonexistent_guide2.txt",
            file_size=0,
            status="completed",
            chunk_count=0,
        )
        db.add(doc)
        await db.commit()

        with patch(
            "app.services.rag_service.build_index",
            side_effect=RuntimeError("rebuild failed"),
        ):
            result = await knowledge_service.delete_doc(db, "doc-rebuild-fail")

        assert result is True
        doc_check = await db.execute(
            select(KnowledgeDoc).where(KnowledgeDoc.id == "doc-rebuild-fail")
        )
        assert doc_check.scalar_one_or_none() is None


# ── 文本解析与文件类型辅助函数 ──────────────────────────────────────────


class TestGetFileType:
    def test_txt(self):
        assert knowledge_service._get_file_type("readme.txt") == "txt"

    def test_docx(self):
        assert knowledge_service._get_file_type("report.docx") == "docx"

    def test_pdf(self):
        assert knowledge_service._get_file_type("paper.pdf") == "pdf"

    def test_unknown_falls_back_to_txt(self):
        assert knowledge_service._get_file_type("malware.exe") == "txt"

    def test_uppercase_ext(self):
        assert knowledge_service._get_file_type("DATA.PDF") == "pdf"


class TestExtractText:
    def test_parse_txt(self, tmp_path):
        f = tmp_path / "note.txt"
        f.write_text("你好，世界。", encoding="utf-8")
        assert knowledge_service._parse_txt(str(f)) == "你好，世界。"

    def test_extract_txt(self, tmp_path):
        f = tmp_path / "note.txt"
        f.write_text("纯文本内容", encoding="utf-8")
        assert knowledge_service._extract_text(str(f), "txt") == "纯文本内容"

    def test_extract_unknown_defaults_to_txt(self, tmp_path):
        f = tmp_path / "note.log"
        f.write_text("日志内容", encoding="utf-8")
        assert knowledge_service._extract_text(str(f), "log") == "日志内容"

    def test_extract_docx(self, tmp_path):
        """docx 解析通过 python-docx，mock 其 Document。"""
        f = tmp_path / "doc.docx"
        f.write_bytes(b"placeholder")

        with patch("app.services.knowledge_service._parse_docx", return_value="docx 文本") as mock_parse:
            result = knowledge_service._extract_text(str(f), "docx")
        assert result == "docx 文本"
        mock_parse.assert_called_once_with(str(f))

    def test_extract_pdf(self, tmp_path):
        """pdf 解析通过 pdfplumber，mock _parse_pdf。"""
        f = tmp_path / "doc.pdf"
        f.write_bytes(b"placeholder")

        with patch("app.services.knowledge_service._parse_pdf", return_value="pdf 文本") as mock_parse:
            result = knowledge_service._extract_text(str(f), "pdf")
        assert result == "pdf 文本"
        mock_parse.assert_called_once_with(str(f))


# ── upload 索引/分块管线 ────────────────────────────────────────────────


def _long_text(repeats: int = 80) -> bytes:
    """生成足够长的中文文本（带句号分隔），确保 chunker 产出多个分块。"""
    sentence = "灵山大佛坐落于无锡太湖之滨，高八十八米，是世界著名的佛教文化景观。"
    return (sentence * repeats).encode("utf-8")


@pytest_asyncio.fixture
async def seeded_area(db):
    area = ScenicArea(id="upload-area", name="上传测试景区")
    db.add(area)
    await db.commit()
    return area


class TestUpload:
    @pytest.mark.asyncio
    async def test_upload_txt_indexes_and_persists_chunks(self, db, seeded_area, tmp_path):
        """完整管线：txt → 解析 → 分块 → 写 doc_chunks → 状态 completed → 重建全局索引。"""
        content = _long_text()

        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch(
                 "app.services.rag_service.build_index",
                 new_callable=AsyncMock,
             ) as mock_rebuild:
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="guide.txt", file_data=content,
            )

            assert doc.status == "completed"
            assert doc.chunk_count >= 1
            assert doc.file_type == "txt"
            assert doc.scenic_area_id == "upload-area"
            # 全局索引在 upload 成功后被重建（替代旧的每文档索引）
            mock_rebuild.assert_awaited_once()

        # 验证 DocChunk 已持久化
        chunk_result = await db.execute(
            select(DocChunk).where(DocChunk.doc_id == doc.id)
        )
        chunks = chunk_result.scalars().all()
        assert len(chunks) == doc.chunk_count
        # chunk_index 应连续从 0 开始
        indexes = sorted(c.chunk_index for c in chunks)
        assert indexes == list(range(doc.chunk_count))

        # 验证上传文件已落盘
        assert doc.file_path is not None
        import os
        assert os.path.exists(doc.file_path)

    @pytest.mark.asyncio
    async def test_upload_empty_text_completes_with_zero_chunks(self, db, seeded_area, tmp_path):
        """空内容 → 无分块 → 状态 completed、chunk_count 0、走早退分支（不重建索引）。"""
        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch(
                 "app.services.rag_service.build_index",
                 new_callable=AsyncMock,
             ) as mock_rebuild:
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="empty.txt", file_data=b"",
            )

            assert doc.status == "completed"
            assert doc.chunk_count == 0
            # 空文档早退（return），不走全局索引重建
            mock_rebuild.assert_not_awaited()

        chunk_result = await db.execute(
            select(DocChunk).where(DocChunk.doc_id == doc.id)
        )
        assert chunk_result.scalars().all() == []

    @pytest.mark.asyncio
    async def test_upload_extract_error_sets_status_error(self, db, seeded_area, tmp_path):
        """_extract_text 抛异常时 → 状态置为 error，不重建全局索引，不向上传播。"""
        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch(
                 "app.services._extract_text",
                 create=True,
             ), \
             patch(
                 "app.services.knowledge_service._extract_text",
                 side_effect=RuntimeError("parse fail"),
             ), \
             patch(
                 "app.services.rag_service.build_index",
                 new_callable=AsyncMock,
             ) as mock_rebuild:
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="broken.txt", file_data=b"some bytes",
            )

            assert doc.status == "error"
            assert doc.chunk_count == 0
            # 解析失败时早退 return，不触发全局索引重建
            mock_rebuild.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_upload_docx_uses_docx_parser(self, db, seeded_area, tmp_path):
        """docx 文件 → file_type=docx → 调用 _parse_docx 提取文本。"""
        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch(
                 "app.services.rag_service.build_index",
                 new_callable=AsyncMock,
             ), \
             patch(
                 "app.services.knowledge_service._parse_docx",
                 return_value="解析出的 docx 文本。" * 60,
             ) as mock_parse_docx:
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="report.docx", file_data=b"binary docx bytes",
            )

            assert doc.file_type == "docx"
            assert doc.status == "completed"
            mock_parse_docx.assert_called_once()

    @pytest.mark.asyncio
    async def test_upload_index_rebuild_failure_keeps_doc_completed(self, db, seeded_area, tmp_path):
        """全局索引重建失败时文档状态仍为 completed（下次启动会重建）。"""
        content = _long_text()

        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch(
                 "app.services.rag_service.build_index",
                 side_effect=RuntimeError("rebuild failed"),
             ):
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="guide.txt", file_data=content,
            )

            # 文档已落盘 + 分块已写入，状态保持 completed
            assert doc.status == "completed"
            assert doc.chunk_count >= 1

    @pytest.mark.asyncio
    async def test_upload_no_per_doc_faiss_index_file(self, db, seeded_area, tmp_path):
        """上传后不应生成每文档独立 faiss 索引文件（死代码已移除）。"""
        content = _long_text()

        with patch("app.services.knowledge_service.settings") as mock_settings, \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock):
            mock_settings.data_dir = str(tmp_path)

            doc = await knowledge_service.upload(
                db, scenic_area_id="upload-area",
                filename="guide.txt", file_data=content,
            )

            # 验证不存在 {doc_id}.index 文件
            faiss_dir = tmp_path / "faiss"
            if faiss_dir.exists():
                per_doc_index = faiss_dir / f"{doc.id}.index"
                assert not per_doc_index.exists()
