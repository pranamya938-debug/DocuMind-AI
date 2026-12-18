"""Lease PDF extraction, chunking and local vector index persistence."""
from __future__ import annotations
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from documind.extractors.pdf_extractor import PDFExtractor
from src.config import CHUNK_OVERLAP, CHUNK_SIZE, INDEX_DIR, OLLAMA_BASE_URL, EMBED_MODEL


def _chunks(text: str, size: int, overlap: int) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Chunk size must be positive and overlap must be smaller than chunk size")
    words = text.split()
    result, start = [], 0
    while start < len(words):
        end = min(start + size, len(words))
        result.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - overlap
    return result


def load_pdf_pages(pdf_bytes: bytes, filename: str) -> list[dict[str, Any]]:
    """Reuse DocuMind's PDF/OCR extractor, retaining native page boundaries when possible."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if len(text.strip()) < PDFExtractor.DIGITAL_TEXT_THRESHOLD:
            # Existing pipeline performs its configured image OCR fallback.
            extracted = PDFExtractor().extract(pdf_bytes, filename)
            combined = extracted.clean_text if extracted.is_success else ""
            all_pages = combined.split("\n\n")
            text = all_pages[number - 1] if number <= len(all_pages) else text
        if text.strip():
            pages.append({"page": number, "text": text.strip()})
    return pages


def build_documents(pages: list[dict[str, Any]], filename: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict[str, Any]]:
    documents = []
    for page in pages:
        for text in _chunks(page["text"], chunk_size, overlap):
            chunk_id = hashlib.sha256(f"{filename}:{page['page']}:{text}".encode()).hexdigest()[:16]
            documents.append({"text": text, "metadata": {"source": Path(filename).name, "page": page["page"], "chunk_id": chunk_id}})
    return documents


def ingest_pdf(pdf_bytes: bytes, filename: str, persist_dir: Path | str = INDEX_DIR) -> dict[str, Any]:
    pages = load_pdf_pages(pdf_bytes, filename)
    documents = build_documents(pages, filename)
    if not documents:
        raise ValueError("No readable text was found in the PDF")
    target = Path(persist_dir)
    target.mkdir(parents=True, exist_ok=True)
    (target / "bm25_documents.json").write_text(json.dumps(documents, indent=2), encoding="utf-8")
    # A manifest is sufficient for the offline BM25 demo. Vector persistence is
    # opportunistic and must never prevent successful local PDF ingestion.
    vector_status = "unavailable"
    try:
        from langchain_ollama import OllamaEmbeddings
        from langchain_chroma import Chroma
        embeddings = OllamaEmbeddings(model=EMBED_MODEL, base_url=OLLAMA_BASE_URL)
        Chroma.from_texts([d["text"] for d in documents], embeddings,
                          metadatas=[d["metadata"] for d in documents],
                          ids=[d["metadata"]["chunk_id"] for d in documents],
                          persist_directory=str(target), collection_name="lease_clauses")
        vector_status = "configured"
    except Exception as exc:
        vector_status = f"unavailable: {type(exc).__name__}"
    return {"pages": len(pages), "chunks": len(documents), "index_dir": str(target), "source": Path(filename).name, "mode": "BM25 offline", "vector_status": vector_status}
