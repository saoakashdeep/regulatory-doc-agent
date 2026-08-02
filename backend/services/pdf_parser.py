import re
from pathlib import Path

import fitz

from backend.config import CHUNK_OVERLAP, CHUNK_SIZE
from backend.schemas.models import DocumentChunk


SECTION_PATTERN = re.compile(
    r"^(?:\d+(?:\.\d+)*\.?\s+|[A-Z][A-Z\s]{3,}$|[IVXLC]+\.\s+)",
    re.MULTILINE,
)


def _detect_section(text: str, fallback: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:3]:
        if SECTION_PATTERN.match(line) and len(line) < 120:
            return line
    return fallback


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind("\n\n", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def parse_pdf(pdf_path: Path, year: int, filename: str) -> list[DocumentChunk]:
    doc = fitz.open(pdf_path)
    chunks: list[DocumentChunk] = []
    current_section = "Introduction"

    for page_index in range(len(doc)):
        page = doc[page_index]
        page_number = page_index + 1
        text = page.get_text("text").strip()
        if not text:
            continue

        current_section = _detect_section(text, current_section)
        page_chunks = _split_text(text, CHUNK_SIZE, CHUNK_OVERLAP)

        for chunk_index, chunk_text in enumerate(page_chunks):
            chunk_id = f"{year}_p{page_number}_c{chunk_index + 1}"
            section = _detect_section(chunk_text, current_section)
            chunks.append(
                DocumentChunk(
                    id=chunk_id,
                    text=chunk_text,
                    year=year,
                    page=page_number,
                    section=section,
                    filename=filename,
                )
            )

    doc.close()
    return chunks
