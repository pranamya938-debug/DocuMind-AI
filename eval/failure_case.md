# Observed evaluation failure and correction

## Failure observed

The first run of `python eval/run_eval.py` passed 10 of 12 cases. The security deposit refund question failed because BM25 returned the security deposit clause, which mentions the deposit amount but says nothing about refund conditions. The rent escalation question failed because the rent clause matched the word “rent” despite containing no escalation schedule. The initial evaluator treated any nonzero overlap as clause evidence.

## Correction

The deterministic evaluator now checks the requested condition's specific terms for these missing-information cases. Deposit overlap alone cannot establish a refund condition, and rent overlap alone cannot establish escalation. The checks require refund/return language or escalation/increase/adjustment language in the retrieved passages.

## Before and after

Before: 10/12 cases passed. After: 12/12 cases passed.

These are deterministic lexical retrieval/evidence checks on the bundled text lease. They do not measure Qwen answer correctness, and the sample file is text rather than a page-structured PDF. Run the Streamlit app with Ollama and a PDF to verify model answers and PDF citations.
