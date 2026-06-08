import os

import faiss
import httpx
import numpy as np

from app.config import settings


_EMBED_BATCH = 32


class FaissIndex:
    def __init__(self) -> None:
        self._index: faiss.IndexFlatIP | None = None
        self._dim: int = 0

    async def _embed(self, texts: list[str]) -> np.ndarray:
        all_embeddings: list[list[float]] = []
        for start in range(0, len(texts), _EMBED_BATCH):
            batch = texts[start : start + _EMBED_BATCH]
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{settings.siliconflow_base_url}/embeddings",
                    headers={"Authorization": f"Bearer {settings.siliconflow_api_key}"},
                    json={
                        "model": settings.embedding_model,
                        "input": batch,
                        "encoding_format": "float",
                    },
                )
            resp.raise_for_status()
            data = resp.json()["data"]
            for item in sorted(data, key=lambda x: x["index"]):
                all_embeddings.append(item["embedding"])
        arr = np.array(all_embeddings, dtype="float32")
        self._dim = arr.shape[1]
        return arr

    async def build(self, texts: list[str]) -> None:
        if not texts:
            return
        embeddings = await self._embed(texts)
        faiss.normalize_L2(embeddings)
        self._index = faiss.IndexFlatIP(self._dim)
        self._index.add(embeddings)

    async def query(self, text: str, top_k: int = 50) -> tuple[list[int], list[float]]:
        if self._index is None:
            return [], []
        embedding = await self._embed([text])
        faiss.normalize_L2(embedding)
        scores, indices = self._index.search(embedding, min(top_k, self._index.ntotal))
        return indices[0].tolist(), scores[0].tolist()

    def save(self, path: str | None = None) -> None:
        path = path or os.path.join(settings.data_dir, "faiss.index")
        if self._index is None:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self._index, path)

    def load(self, path: str | None = None) -> bool:
        path = path or os.path.join(settings.data_dir, "faiss.index")
        if not os.path.exists(path):
            return False
        self._index = faiss.read_index(path)
        self._dim = self._index.d
        return True
