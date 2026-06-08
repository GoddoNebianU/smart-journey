import jieba
from rank_bm25 import BM25Okapi


def _tokenize(text: str) -> list[str]:
    return [w for w in jieba.lcut(text) if len(w) >= 2]


class BM25Index:
    def __init__(self) -> None:
        self._bm25: BM25Okapi | None = None
        self._tokenized_corpus: list[list[str]] = []

    def build(self, docs: list[str]) -> None:
        self._tokenized_corpus = [_tokenize(d) for d in docs]
        self._bm25 = BM25Okapi(self._tokenized_corpus)

    def query(self, text: str, top_k: int = 50) -> list[int]:
        if self._bm25 is None:
            return []
        tokens = _tokenize(text)
        scores = self._bm25.get_scores(tokens)
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return ranked[:top_k]
