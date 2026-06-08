import pytest

from app.core.rag.chunker import chunk_text, _split_by_punctuation


class TestSplitByPunctuation:
    def test_chinese_sentence_end(self):
        parts = _split_by_punctuation("你好。世界！")
        assert parts == ["你好。", "世界！"]

    def test_no_punctuation(self):
        parts = _split_by_punctuation("你好世界")
        assert parts == ["你好世界"]

    def test_empty_string(self):
        parts = _split_by_punctuation("")
        assert parts == []

    def test_newline_split(self):
        parts = _split_by_punctuation("第一段\n第二段")
        assert parts == ["第一段\n", "第二段"]

    def test_semicolon_split(self):
        parts = _split_by_punctuation("前半；后半")
        assert parts == ["前半；", "后半"]


class TestChunkText:
    def test_basic_chunking(self):
        text = "这是一段测试文本。它包含多个句子。每个句子都不太长。"
        chunks = chunk_text(text, "doc-1", "test.txt")
        assert len(chunks) >= 1
        assert all(c["source_doc_id"] == "doc-1" for c in chunks)
        assert all(c["source_filename"] == "test.txt" for c in chunks)
        assert chunks[0]["chunk_index"] == 0

    def test_empty_text(self):
        chunks = chunk_text("", "doc-1", "test.txt")
        assert chunks == []

    def test_whitespace_only(self):
        chunks = chunk_text("   \n  ", "doc-1", "test.txt")
        assert chunks == []

    def test_single_long_text(self):
        text = "这是一句话。" * 200
        chunks = chunk_text(text, "doc-1", "test.txt", chunk_size=512)
        assert len(chunks) > 1
        assert all(len(c["content"]) <= 600 for c in chunks)

    def test_chunk_overlap(self):
        text = "第一句话的内容。第二句话的内容。第三句话的内容。"
        chunks = chunk_text(text, "doc-1", "test.txt", chunk_size=20, chunk_overlap=5)
        assert len(chunks) >= 2

    def test_preserves_content(self):
        text = "灵山大佛是世界著名的大佛之一。"
        chunks = chunk_text(text, "doc-1", "test.txt")
        combined = "".join(c["content"] for c in chunks)
        assert "灵山大佛" in combined
