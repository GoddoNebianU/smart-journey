import re

CHUNK_SIZE = 512
CHUNK_OVERLAP = 64
_SENTENCE_END = re.compile(r"[。！？；\n]")


def _split_by_punctuation(text: str) -> list[str]:
    parts = []
    last = 0
    for m in _SENTENCE_END.finditer(text):
        end = m.end()
        parts.append(text[last:end])
        last = end
    if last < len(text):
        parts.append(text[last:])
    return parts


def chunk_text(
    text: str,
    source_doc_id: str,
    source_filename: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    if not text or not text.strip():
        return []

    sentences = _split_by_punctuation(text)

    chunks: list[dict] = []
    current = ""
    for s in sentences:
        if len(current) + len(s) > chunk_size and current:
            chunks.append(current)
            current = current[-chunk_overlap:] if chunk_overlap > 0 else ""
        current += s
    if current.strip():
        chunks.append(current)

    result = []
    for i, content in enumerate(chunks):
        result.append({
            "content": content.strip(),
            "source_doc_id": source_doc_id,
            "chunk_index": i,
            "source_filename": source_filename,
        })
    return result
