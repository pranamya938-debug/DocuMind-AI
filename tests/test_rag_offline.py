"""Focused tests for offline extractive lease answers."""
import unittest
from unittest.mock import patch

from src.rag.retriever import answer_question


def retrieval_result(text, chunk_id="chunk-1"):
    return ([{"text": text, "metadata": {"source": "lease.pdf", "page": 7, "chunk_id": chunk_id}, "score": 0.2}],
            {"retrieval_ms": 1.0, "bm25_hits": 1, "dense_hits": 0, "returned": 1})


class TestOfflineExtractiveAnswers(unittest.TestCase):
    @patch("src.rag.retriever.retrieve", return_value=retrieval_result("The lease continues for a term of 03 years."))
    def test_duration_answer_is_extractive_and_cited(self, _retrieve):
        result = answer_question("What is the lease duration?")
        self.assertIn("Extracted evidence", result["answer"])
        self.assertIn("term of 03 years", result["answer"])
        self.assertIn("lease.pdf, page 7, chunk chunk-1", result["answer"])
        self.assertEqual(result["retrieval"]["generation"], "not used")

    @patch("src.rag.retriever.retrieve", return_value=retrieval_result("Rent is Rs ______ per month."))
    def test_blank_rent_marked_unfilled(self, _retrieve):
        result = answer_question("What is the monthly rent?")
        self.assertIn("Rs ______", result["answer"])
        self.assertIn("Template field is blank", result["answer"])

    @patch("src.rag.retriever.retrieve", return_value=retrieval_result("The lessor maintains the building."))
    def test_missing_security_deposit_explicitly_not_specified(self, _retrieve):
        result = answer_question("Is a security deposit specified?")
        self.assertIn("not specified", result["answer"])

    @patch("src.rag.retriever.retrieve", return_value=([], {"retrieval_ms": 1.0, "bm25_hits": 0, "dense_hits": 0, "returned": 0}))
    def test_no_retrieved_evidence_does_not_invent_answer(self, _retrieve):
        result = answer_question("What is the notice period?")
        self.assertIn("not specified", result["answer"])
        self.assertNotIn("days", result["answer"])


if __name__ == "__main__":
    unittest.main()
