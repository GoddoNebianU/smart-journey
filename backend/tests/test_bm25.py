from app.core.rag.bm25_index import BM25Index


class TestBM25Index:
    def test_build_and_query(self):
        idx = BM25Index()
        docs = [
            "灵山大佛是著名的佛教景点",
            "九龙灌浴每天都有精彩表演",
            "梵宫内部装饰金碧辉煌",
        ]
        idx.build(docs)
        results = idx.query("大佛", top_k=2)
        assert len(results) <= 2
        assert 0 in results

    def test_empty_query_without_build(self):
        idx = BM25Index()
        results = idx.query("测试", top_k=5)
        assert results == []

    def test_query_returns_ranked(self):
        idx = BM25Index()
        docs = [
            "佛教佛教佛教",
            "灵山大佛是佛教圣地",
            "九龙灌浴表演",
        ]
        idx.build(docs)
        results = idx.query("佛教", top_k=3)
        assert results[0] == 0

    def test_top_k_limit(self):
        idx = BM25Index()
        docs = [f"文档{i}" for i in range(20)]
        idx.build(docs)
        results = idx.query("文档", top_k=5)
        assert len(results) == 5

    def test_chinese_tokenization(self):
        idx = BM25Index()
        docs = ["无锡灵山胜境景区位于江苏省无锡市"]
        idx.build(docs)
        results = idx.query("灵山景区", top_k=1)
        assert len(results) == 1
