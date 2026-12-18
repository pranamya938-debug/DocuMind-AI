"""Offline BM25 retrieval and evidence-only answers with optional dense hits."""
from __future__ import annotations
import json
import re
import time
from pathlib import Path
from typing import Any

from src.config import INDEX_DIR, OLLAMA_BASE_URL, EMBED_MODEL, CHAT_MODEL, NUM_CTX, RETRIEVAL_K
from src.prompts import SYSTEM_PROMPT

STOP = {"what", "when", "where", "which", "does", "the", "and", "for", "are", "lease", "agreement", "about", "tell", "me", "is", "of", "in", "to", "a", "an", "please", "find", "show", "explain", "under", "this", "that"}

def _terms(value: str, expand: bool = True) -> list[str]:
    tokens = [x for x in re.findall(r"[a-z0-9$%]+", value.lower()) if x not in STOP]
    if not expand:
        return [x[:-1] if len(x) > 4 and x.endswith("s") and not x.endswith("ss") else x for x in tokens]
    tokens = [x[:-1] if len(x) > 4 and x.endswith("s") and not x.endswith("ss") else x for x in tokens]
    expanded = []
    for token in tokens:
        expanded.append(token)
        # Small transparent synonym expansion for lease-audit query language.
        if token in {"duration", "tenure", "period", "term"}: expanded.extend(["term", "period", "years"])
        if token in {"rent", "rental", "payment", "charges"}: expanded.extend(["rent", "monthly", "rate"])
        if token in {"maintenance", "repair", "upkeep"}: expanded.extend(["maintenance", "maintain", "services"])
        if token in {"obligations", "duties", "responsibilities"}: expanded.extend(["shall", "agrees", "responsibility", "payment"])
        if token in {"arbitration", "arbitrator", "dispute", "resolution"}: expanded.extend(["dispute", "arbitrator", "settlement"])
    return expanded

def _bm25_scores(query: str, documents: list[dict[str, Any]]) -> list[tuple[int, float]]:
    try:
        from rank_bm25 import BM25Okapi
        engine = BM25Okapi([_terms(d["text"]) for d in documents])
        return sorted(enumerate(engine.get_scores(_terms(query))), key=lambda x: x[1], reverse=True)
    except ImportError:
        # BM25Okapi-style score fallback. IDF downweights terms found in many
        # chunks, and length normalization prevents long chunks winning ties.
        terms = _terms(query)
        tokenized = [_terms(d["text"], expand=False) for d in documents]
        n_docs = len(tokenized)
        avg_len = sum(map(len, tokenized)) / max(n_docs, 1)
        document_frequency = {term: sum(term in set(tokens) for tokens in tokenized) for term in set(terms)}
        scores = []
        k1, b = 1.5, 0.75
        for i, words in enumerate(tokenized):
            length = len(words)
            score = 0.0
            for term in terms:
                freq = words.count(term)
                df = document_frequency[term]
                idf = max(0.0, __import__("math").log(1 + (n_docs - df + 0.5) / (df + 0.5)))
                denom = freq + k1 * (1 - b + b * length / max(avg_len, 1))
                score += idf * freq * (k1 + 1) / denom if freq else 0.0
            scores.append((i, score))
        return sorted(scores, key=lambda x: (x[1], -x[0]), reverse=True)

def retrieve(query: str, persist_dir: Path | str = INDEX_DIR, k: int = RETRIEVAL_K) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    started = time.perf_counter()
    target = Path(persist_dir)
    manifest = target / "bm25_documents.json"
    if not manifest.is_file():
        raise FileNotFoundError("No lease index found. Ingest a PDF first.")
    documents = json.loads(manifest.read_text(encoding="utf-8"))
    bm25 = [(idx, score) for idx, score in _bm25_scores(query, documents) if score > 0][:k]
    dense: list[tuple[int, float]] = []
    try:
        from langchain_ollama import OllamaEmbeddings
        from langchain_chroma import Chroma
        store = Chroma(persist_directory=str(target), collection_name="lease_clauses", embedding_function=OllamaEmbeddings(model=EMBED_MODEL, base_url=OLLAMA_BASE_URL))
        for rank, (doc, distance) in enumerate(store.similarity_search_with_score(query, k=k)):
            hit = next((i for i, item in enumerate(documents) if item["metadata"]["chunk_id"] == doc.metadata.get("chunk_id")), None)
            if hit is None:
                hit = next((i for i, item in enumerate(documents) if item["text"] == doc.page_content), None)
            if hit is not None:
                dense.append((hit, float(distance)))
    except ImportError:
        pass
    except Exception:
        # Keep keyword retrieval available when Ollama or the local vector store
        # is offline. The returned retrieval metadata exposes the dense hit count.
        dense = []
    fused: dict[int, float] = {}
    for rank, (idx, _) in enumerate(bm25): fused[idx] = fused.get(idx, 0) + 1 / (60 + rank + 1)
    for rank, (idx, _) in enumerate(dense): fused[idx] = fused.get(idx, 0) + 1 / (60 + rank + 1)
    ordered = sorted(fused, key=fused.get, reverse=True)[:k]
    hits = [{**documents[i], "score": fused[i]} for i in ordered]
    return hits, {"retrieval_ms": round((time.perf_counter() - started) * 1000, 2), "bm25_hits": len(bm25), "dense_hits": len(dense), "returned": len(hits)}

def answer_question(query: str, persist_dir: Path | str = INDEX_DIR, k: int = RETRIEVAL_K) -> dict[str, Any]:
    hits, retrieval_info = retrieve(query, persist_dir, k)
    evidence_terms = {
        "duration": ["duration", "tenure", "term", "year", "commence", "period"],
        "rent": ["rent", "monthly", "rate", "payment"],
        "maintenance": ["maintenance", "maintain", "repair", "services"],
        "obligations": ["lessor", "lessee", "shall", "agrees", "responsibility"],
        "arbitration": ["arbitrator", "arbitration", "dispute", "settlement"],
        "deposit": ["deposit", "security", "advance"],
    }
    qterms = set(_terms(query))
    topics = [topic for topic, terms in evidence_terms.items() if qterms.intersection(_terms(" ".join(terms), expand=False))]
    # Look across ranked passages for clause-specific evidence, rather than
    # treating any generic lease-word match as an answer.
    selected = []
    for hit in hits:
        body_terms = set(_terms(hit["text"], expand=False))
        matched = [topic for topic in topics if body_terms.intersection(evidence_terms[topic])]
        if matched:
            selected.append((hit, matched))
    if not topics:
        selected = [(h, []) for h in hits[:1]]

    if not selected:
        response = "The requested information is not specified in the retrieved lease passages. No matching passage was found, so there is no clause citation to provide."
    else:
        excerpts = []
        for hit, matched in selected[:3]:
            text = " ".join(hit["text"].split())
            # Explicitly flag template blanks within relevant evidence.
            blank = bool(re.search(r"_{3,}|�{2,}|…{2,}|\.{3,}", text))
            if blank:
                text += " [Template field is blank or unfilled.]"
            meta = hit["metadata"]
            excerpts.append(f"{text} [{meta['source']}, page {meta['page']}, chunk {meta['chunk_id']}]")
        response = "Extracted evidence (verbatim passages):\n\n" + "\n\n".join(excerpts)
        if "deposit" in topics and not any(set(_terms(h["text"], expand=False)).intersection(evidence_terms["deposit"]) for h, _ in selected):
            response += "\n\nA security deposit amount or condition is not specified in the retrieved text."
    retrieval_info.update({"answer_mode": "extractive offline", "generation": "not used"})
    return {"answer": response, "sources": hits, "retrieval": retrieval_info, "session_id": None, "langfuse_status": "not configured"}
