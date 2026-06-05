from __future__ import annotations

import json
from pathlib import Path

import faiss
import numpy as np
from openai import OpenAI

from app.config import settings
from app.utils.logging import logger
from app.core.rag.constants import _EMBED_BATCH_SIZE, _load_demo_attractions, _ROUTES_QA
from app.core.rag.loaders import load_structured_docx, load_guide_docx, load_behavior_xlsx


class KnowledgeBuilder:
    def __init__(self) -> None:
        self.output_path = Path(settings.DATA_PROCESSED_PATH)
        self.vector_path = Path(settings.VECTOR_STORE_PATH)
        self.output_path.mkdir(parents=True, exist_ok=True)
        self.vector_path.mkdir(parents=True, exist_ok=True)

    load_structured_docx = staticmethod(load_structured_docx)
    load_guide_docx = staticmethod(load_guide_docx)
    load_behavior_xlsx = staticmethod(load_behavior_xlsx)

    def generate_qa_pairs(self, structured_data: list[dict]) -> list[dict]:
        qa_pairs: list[dict] = []
        for item in structured_data:
            name = item.get("name", "")
            desc = item.get("description", "")
            category = item.get("category", "")
            ot = item.get("open_time", "")
            tp = item.get("ticket_price", "")
            if not name:
                continue
            qa_pairs.append({
                "question": f"请介绍一下{name}",
                "answer": f"{name}{'（' + category + '）' if category else ''}：{desc}"
                          + (f" 开放时间：{ot}。" if ot else "")
                          + (f" 门票：{tp}。" if tp else ""),
                "source": name,
            })
            qa_pairs.append({
                "question": f"{name}有什么特色？",
                "answer": f"{name}的特色：{desc}",
                "source": name,
            })
            if ot:
                qa_pairs.append({
                    "question": f"{name}开放时间是什么时候？",
                    "answer": f"{name}的开放时间为{ot}。",
                    "source": name,
                })
            if tp:
                qa_pairs.append({
                    "question": f"{name}门票多少钱？",
                    "answer": f"{name}门票：{tp}。",
                    "source": name,
                })
        for qa in _ROUTES_QA:
            qa_pairs.append({"question": qa["question"], "answer": qa["answer"], "source": "路线推荐"})
        return qa_pairs

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
        if not text:
            return []
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start += chunk_size - overlap
        return chunks

    def build(self, raw_data_dir: str | None = None) -> None:
        raw_dir = Path(raw_data_dir) if raw_data_dir else Path(settings.DATA_RAW_PATH)
        all_texts: list[str] = []
        all_metadata: list[dict] = []
        has_files = False
        if raw_dir.exists():
            for fp in sorted(raw_dir.iterdir()):
                if fp.suffix == ".docx":
                    has_files = True
                    for item in load_structured_docx(str(fp)):
                        text = " ".join(str(v) for v in item.values() if v)
                        if text.strip():
                            all_texts.append(text.strip())
                            all_metadata.append({"source": fp.name, "type": "structured", **item})
                    for chunk in load_guide_docx(str(fp)):
                        if chunk["text"].strip():
                            all_texts.append(chunk["text"].strip())
                            all_metadata.append({"source": fp.name, "type": "guide", "heading": chunk["heading"]})
                elif fp.suffix == ".xlsx":
                    has_files = True
                    for row in load_behavior_xlsx(str(fp)):
                        text = " ".join(str(v) for v in row.values() if v)
                        if text.strip():
                            all_texts.append(text.strip())
                            all_metadata.append({"source": fp.name, "type": "behavior", **row})
        if not has_files:
            demo_attractions = _load_demo_attractions()
            for attraction in demo_attractions:
                text = f"{attraction['name']}（{attraction['category']}）：{attraction['description']}"
                ot = attraction.get("open_time")
                tp = attraction.get("ticket_price")
                if ot:
                    text += f" 开放时间：{ot}。"
                if tp:
                    text += f" 门票：{tp}。"
                all_texts.append(text)
                all_metadata.append({"source": "demo", "type": "attraction", **attraction})
            for qa in self.generate_qa_pairs(demo_attractions):
                all_texts.append(f"问：{qa['question']}\n答：{qa['answer']}")
                all_metadata.append({"source": "demo_qa", "type": "qa", **qa})

        chunk_texts: list[str] = []
        chunk_meta: list[dict] = []
        for idx, (text, meta) in enumerate(zip(all_texts, all_metadata)):
            for ci, chunk in enumerate(self.chunk_text(text)):
                if chunk.strip():
                    chunk_texts.append(chunk.strip())
                    chunk_meta.append({**meta, "chunk_index": ci, "parent_index": idx})
        if not chunk_texts:
            return

        client = OpenAI(api_key=settings.SILICONFLOW_API_KEY, base_url=settings.SILICONFLOW_BASE_URL)
        all_embeddings: list[list[float]] = []
        for i in range(0, len(chunk_texts), _EMBED_BATCH_SIZE):
            batch = chunk_texts[i : i + _EMBED_BATCH_SIZE]
            resp = client.embeddings.create(model=settings.EMBEDDING_MODEL, input=batch, encoding_format="float")
            all_embeddings.extend([d.embedding for d in resp.data])

        embeddings = np.array(all_embeddings, dtype="float32")
        faiss.normalize_L2(embeddings)
        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)

        self.vector_path.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.vector_path / "index.faiss"))
        with open(self.vector_path / "chunks.json", "w", encoding="utf-8") as f:
            json.dump({"chunks": chunk_texts, "metadata": chunk_meta}, f, ensure_ascii=False, indent=2)
        logger.info(f"FAISS index built: {len(chunk_texts)} chunks, dim={dim}")
