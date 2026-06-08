from collections import OrderedDict

MAX_CACHE_SIZE = 100
MIN_RELEVANCE = 0.7


class AnswerCache:
    def __init__(self, max_size: int = MAX_CACHE_SIZE) -> None:
        self._store: OrderedDict[str, str] = OrderedDict()
        self._max_size = max_size

    def get(self, query: str) -> str | None:
        if query in self._store:
            self._store.move_to_end(query)
            return self._store[query]
        return None

    def set(self, query: str, answer: str, relevance: float = 1.0) -> None:
        if relevance < MIN_RELEVANCE:
            return
        if query in self._store:
            self._store.move_to_end(query)
            self._store[query] = answer
            return
        if len(self._store) >= self._max_size:
            self._store.popitem(last=False)
        self._store[query] = answer
