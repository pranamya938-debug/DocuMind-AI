"""Deterministic retrieval and evidence checks on the bundled sample lease."""
import json
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.rag.ingest import build_documents
from src.rag.retriever import _bm25_scores

def main():
    lease = (ROOT / "samples" / "sample_contract.txt").read_text(encoding="utf-8")
    pages = [{"page": 1, "text": lease}]
    documents = build_documents(pages, "sample_contract.txt", chunk_size=110, overlap=20)
    cases = json.loads((ROOT / "eval" / "dataset.json").read_text(encoding="utf-8"))
    results = []
    for case in cases:
        ranked = _bm25_scores(case["question"], documents)[:3]
        evidence = " ".join(documents[i]["text"] for i, _ in ranked)
        has_citation = any("source" in documents[i]["metadata"] and "page" in documents[i]["metadata"] for i, _ in ranked)
        coverage = all(word.lower() in evidence.lower() for word in case["keywords"])
        clause_found = bool(ranked) and ranked[0][1] > 0
        refusal_expected = case["should_refuse"]
        if refusal_expected:
            # Generic clause overlap (for example, "deposit") does not establish
            # the specific requested condition (refund terms).
            topic_terms = {"deposit_refund": ["refund", "returned", "return"],
                           "rent_escalation": ["escalat", "increase", "adjustment"],
                           "pets": ["pet", "animal"]}.get(case["clause"], [])
            specific_evidence = any(term in evidence.lower() for term in topic_terms)
            passed = not specific_evidence
        else:
            passed = clause_found and coverage and has_citation
        results.append({"id": case["id"], "pass": passed, "clause_found": clause_found, "keyword_coverage": coverage, "citation_metadata": has_citation, "top_score": round(ranked[0][1], 4) if ranked else 0})
    total = len(results)
    passed = sum(row["pass"] for row in results)
    output = {"passed": passed, "total": total, "results": results}
    print(json.dumps(output, indent=2))
    (ROOT / "eval" / "last_results.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    return 0 if passed == total else 1

if __name__ == "__main__":
    raise SystemExit(main())
