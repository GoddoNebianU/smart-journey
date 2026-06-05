from __future__ import annotations

from openpyxl import load_workbook
from docx import Document as DocxDocument


def load_structured_docx(file_path: str) -> list[dict]:
    doc = DocxDocument(file_path)
    rows: list[dict] = []
    for table in doc.tables:
        header: list[str] = []
        for i, row in enumerate(table.rows):
            cells = [cell.text.strip() for cell in row.cells]
            if i == 0:
                header = cells
                continue
            if len(header) == len(cells):
                rows.append(dict(zip(header, cells)))
    return rows


def load_guide_docx(file_path: str) -> list[dict]:
    doc = DocxDocument(file_path)
    chunks: list[dict] = []
    current_heading = ""
    current_text: list[str] = []
    for para in doc.paragraphs:
        style_name = getattr(para.style, "name", "") or ""
        if style_name.startswith("Heading"):
            if current_text:
                text = "\n".join(current_text).strip()
                if text:
                    chunks.append({"heading": current_heading, "text": text})
            current_heading = para.text.strip()
            current_text = []
        else:
            current_text.append(para.text)
    if current_text:
        text = "\n".join(current_text).strip()
        if text:
            chunks.append({"heading": current_heading, "text": text})
    return chunks


def load_behavior_xlsx(file_path: str) -> list[dict]:
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        wb.close()
        return []
    rows_iter = ws.iter_rows(values_only=True)
    header: list[str] = []
    results: list[dict] = []
    for i, row in enumerate(rows_iter):
        if i == 0:
            header = [str(c or "") for c in row]
            continue
        row_vals = [str(c or "") for c in row]
        if len(header) == len(row_vals):
            results.append(dict(zip(header, row_vals)))
    wb.close()
    return results
