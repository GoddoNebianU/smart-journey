from __future__ import annotations

from app.core.rag.tokenizer import simple_tokenize


class Reranker:
    def rerank(self, query: str, results: list[dict], top_k: int = 5) -> list[dict]:
        if not results:
            return []

        query_tokens = set(simple_tokenize(query))
        query_chars = set(query)

        scored: list[tuple[float, dict]] = []
        for r in results:
            text = r.get("text", "")
            text_tokens = set(simple_tokenize(text))
            text_chars = set(text)

            token_overlap = len(query_tokens & text_tokens) / max(len(query_tokens), 1)
            char_overlap = len(query_chars & text_chars) / max(len(query_chars), 1)
            original_score = float(r.get("score", r.get("hybrid_score", 0.0)))

            rerank_score = (
                0.3 * token_overlap
                + 0.2 * char_overlap
                + 0.5 * min(original_score, 1.0)
            )
            scored.append((rerank_score, r))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [r.copy() for _, r in scored[:top_k]]
