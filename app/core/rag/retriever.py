from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import faiss
import numpy as np
from openai import OpenAI

from app.config import settings
from app.core.rag.constants import _EMBED_BATCH_SIZE
from app.core.rag.tokenizer import simple_tokenize


class Retriever:
    def __init__(self) -> None:
        self.client = OpenAI(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
        )
        self.index: faiss.Index | None = None
        self.chunks: list[dict] = []

    def load_index(self) -> None:
        vector_path = Path(settings.VECTOR_STORE_PATH)
        self.index = faiss.read_index(str(vector_path / "index.faiss"))
        with open(vector_path / "chunks.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        chunks_list = data.get("chunks", [])
        metadata_list = data.get("metadata", [])
        self.chunks = []
        for i, text in enumerate(chunks_list):
            meta = metadata_list[i] if i < len(metadata_list) else {}
            self.chunks.append({"text": text, **meta})

    def embed(self, texts: list[str]) -> np.ndarray:
        all_embeddings: list[list[float]] = []
        for i in range(0, len(texts), _EMBED_BATCH_SIZE):
            batch = texts[i : i + _EMBED_BATCH_SIZE]
            resp = self.client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=batch,
                encoding_format="float",
            )
            all_embeddings.extend([d.embedding for d in resp.data])
        embeddings = np.array(all_embeddings, dtype="float32")
        faiss.normalize_L2(embeddings)
        return embeddings

    def vector_search(self, query: str, top_k: int = 20) -> list[dict]:
        if self.index is None or not self.chunks:
            return []
        query_vec = self.embed([query])
        k = min(top_k, len(self.chunks))
        scores, indices = self.index.search(query_vec, k)
        results: list[dict] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            chunk = self.chunks[idx].copy()
            chunk["score"] = float(score)
            chunk["chunk_index"] = int(idx)
            chunk["search_type"] = "vector"
            results.append(chunk)
        return results

    def bm25_search(self, query: str, top_k: int = 20) -> list[dict]:
        if not self.chunks:
            return []
        query_tokens = simple_tokenize(query)
        if not query_tokens:
            return []
        query_counter = Counter(query_tokens)

        n_docs = len(self.chunks)
        df: Counter[str] = Counter()
        doc_tokens_list: list[Counter] = []
        for chunk in self.chunks:
            tokens = simple_tokenize(chunk["text"])
            tc = Counter(tokens)
            doc_tokens_list.append(tc)
            for term in tc:
                df[term] += 1

        scored: list[tuple[float, int]] = []
        for doc_idx, (tc, chunk) in enumerate(zip(doc_tokens_list, self.chunks)):
            score = 0.0
            for term in query_counter:
                if term in tc:
                    tf = tc[term] / (sum(tc.values()) or 1)
                    idf = math.log((n_docs + 1) / (df.get(term, 0) + 1)) + 1
                    score += tf * idf
            scored.append((score, doc_idx))

        scored.sort(key=lambda x: x[0], reverse=True)
        results: list[dict] = []
        for score, doc_idx in scored[:top_k]:
            if score <= 0:
                continue
            chunk = self.chunks[doc_idx].copy()
            chunk["score"] = score
            chunk["chunk_index"] = doc_idx
            chunk["search_type"] = "bm25"
            results.append(chunk)
        return results

    def hybrid_search(self, query: str, top_k: int = 15, alpha: float = 0.7) -> list[dict]:
        vector_results = self.vector_search(query, top_k=top_k * 2)
        bm25_results = self.bm25_search(query, top_k=top_k * 2)

        merged: dict[int, dict] = {}

        max_vscore = max((r["score"] for r in vector_results), default=1.0) or 1.0
        for r in vector_results:
            chunk_idx = r.get("chunk_index", id(r))
            merged[chunk_idx] = r.copy()
            merged[chunk_idx]["hybrid_score"] = alpha * (r["score"] / max_vscore)

        max_bscore = max((r["score"] for r in bm25_results), default=1.0) or 1.0
        for r in bm25_results:
            chunk_idx = r.get("chunk_index", id(r))
            bm25_norm = (r["score"] / max_bscore) * (1 - alpha)
            if chunk_idx in merged:
                merged[chunk_idx]["hybrid_score"] = merged[chunk_idx]["hybrid_score"] + bm25_norm
            else:
                merged[chunk_idx] = r.copy()
                merged[chunk_idx]["hybrid_score"] = bm25_norm

        results = sorted(merged.values(), key=lambda x: x.get("hybrid_score", 0), reverse=True)
        return results[:top_k]
