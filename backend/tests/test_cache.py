from app.core.cache import AnswerCache


class TestAnswerCache:
    def test_set_and_get(self):
        cache = AnswerCache()
        cache.set("你好", "你好！有什么可以帮你的？", relevance=0.8)
        assert cache.get("你好") == "你好！有什么可以帮你的？"

    def test_get_missing(self):
        cache = AnswerCache()
        assert cache.get("不存在的key") is None

    def test_low_relevance_not_cached(self):
        cache = AnswerCache()
        cache.set("q", "a", relevance=0.3)
        assert cache.get("q") is None

    def test_exactly_min_relevance(self):
        cache = AnswerCache()
        cache.set("q", "a", relevance=0.7)
        assert cache.get("q") == "a"

    def test_lru_eviction(self):
        cache = AnswerCache(max_size=3)
        cache.set("q1", "a1", relevance=0.8)
        cache.set("q2", "a2", relevance=0.8)
        cache.set("q3", "a3", relevance=0.8)
        cache.set("q4", "a4", relevance=0.8)
        assert cache.get("q1") is None
        assert cache.get("q4") == "a4"

    def test_update_existing(self):
        cache = AnswerCache()
        cache.set("q", "old", relevance=0.8)
        cache.set("q", "new", relevance=0.9)
        assert cache.get("q") == "new"

    def test_lru_access_reorder(self):
        cache = AnswerCache(max_size=3)
        cache.set("q1", "a1", relevance=0.8)
        cache.set("q2", "a2", relevance=0.8)
        cache.set("q3", "a3", relevance=0.8)
        cache.get("q1")
        cache.set("q4", "a4", relevance=0.8)
        assert cache.get("q1") == "a1"
        assert cache.get("q2") is None
