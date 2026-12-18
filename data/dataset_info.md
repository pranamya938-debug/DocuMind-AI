# Dataset information

## Dataset and provenance

- **Name:** Contract Understanding Atticus Dataset (CUAD) v1.
- **Original publisher:** The Atticus Project, Inc. [CUAD project page](https://www.atticusprojectai.org/cuad/) and [official repository](https://github.com/The-Atticus-Project/cuad).
- **Mirror used for this project:** [Hugging Face PDF mirror](https://huggingface.co/datasets/dvgodoy/CUAD_v1_Contract_Understanding_PDF).
- **Reported dataset size:** The mirror documents 509 commercial legal contracts (the original CUAD contains 510). Its PDF dataset page reports approximately 139 MB.
- **License:** CC BY 4.0 according to the CUAD publisher and mirror dataset card. Attribute The Atticus Project and cite Hendrycks et al., “CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review,” NeurIPS 2021, https://arxiv.org/abs/2103.06268.
- **Download method:** The mirror stores records in `data/train-00000-of-00001.parquet`, with fields `file_name`, `pdf_bytes_base64`, and `text`. Decode the selected row's base64 PDF bytes to create its original PDF.

## Local sample files

No CUAD sample PDFs have been downloaded into this checkout. `data/contracts/` is intended for the original PDFs after download. No generated document is represented as a source dataset item.

## Contents and relevance

CUAD contains commercial contracts annotated for 41 legal clause categories. Categories relevant to contract review can include agreement term, renewal, termination, governing law, indemnification, limitation of liability, and license grant. These are commercial contracts and are not represented as residential rental or lease agreements. The first record in the published mirror is a co-branding and advertising agreement, so it is unsuitable for a residential lease demo. Select a contract based on its actual title and text, and describe its contract type accurately.

## Limitations

- The dataset is not a rental agreement corpus. It does not reliably cover residential lease topics such as deposits, lock-in periods, or tenant notice terms.
- Contracts can contain confidentiality redactions and are drawn from corporate transactions.
- The PDF mirror packages every contract in a large parquet shard, which can be inconvenient when only a few examples are needed.
- Dataset license information is not a substitute for checking the rights and attribution of the underlying individual contract documents before redistribution.

## Reproducible download for 1–3 PDFs

Install `huggingface_hub` and `pyarrow`, then run this script from the repository root. It downloads the shard and decodes the first row. Inspect the resulting filename and contents before describing the contract. To choose further records, change `slice(0, 1)` to a small row interval. The parquet shard is large even though only a few PDFs are saved.

```powershell
python -m pip install huggingface_hub pyarrow
@'
from base64 import b64decode
from pathlib import Path
from huggingface_hub import hf_hub_download
import pyarrow.parquet as pq

shard = hf_hub_download(
    "dvgodoy/CUAD_v1_Contract_Understanding_PDF",
    "data/train-00000-of-00001.parquet",
    repo_type="dataset",
)
rows = pq.read_table(shard, columns=["file_name", "pdf_bytes_base64"]).slice(0, 1).to_pylist()
out_dir = Path("data/contracts")
out_dir.mkdir(parents=True, exist_ok=True)
for row in rows:
    path = out_dir / Path(row["file_name"]).name
    path.write_bytes(b64decode(row["pdf_bytes_base64"]))
    print(path, path.stat().st_size)
'@ | python -
```

## Download attempt in this checkout

The official Model Tenancy Act PDF URL previously found through Ministry search returned HTTP 404. For CUAD, Hugging Face API access succeeded for repository metadata and the README, but the data shard download timed out while reading `https://huggingface.co/datasets/dvgodoy/CUAD_v1_Contract_Understanding_PDF/resolve/main/data/train-00000-of-00001.parquet`. Retrying with `HF_HUB_DISABLE_XET=1` also timed out. The `datasets` package installation separately failed after PyPI read timeouts. No CUAD PDF was obtained or tested in this run.

## Government lease template source requested for demonstration

- **Source:** Directorate of Coordination Police Wireless (DCPW), Ministry of Home Affairs, Government of India, [original tender PDF URL](https://dcpw.gov.in/tenderdoc/tenderdoc.pdf).
- **Document title from indexed PDF text:** E-Tender for hiring office premises for an Inter State Police Wireless Station at Manglagiri, Andhra Pradesh. The file itself is a tender document that contains the lease format as an annexure. It is not a completed residential rental contract.
- **Page count and annexure pages:** The indexed copy reports 29 PDF pages. It identifies “ANNEXURE VII — FORMAT FOR STANDARD LEASE AGREEMENT” on PDF pages 24–28 (1-based), i.e. zero-based indexes 23–27. This range is identified from indexed PDF text, not from a local binary inspection.
- **Actual PDF downloaded:** No. Requests to the legacy URL redirected to `https://dcpw.mha.gov.in/tenderdoc/tenderdoc.pdf`. That destination returned HTTP 404 with `Content-Type: text/html`. The saved temporary response was 281,814 bytes of HTML beginning `<!DOCTYPE html>`, and `pypdf.PdfReader` rejected it with `invalid pdf header: b'<!DOC'` and `EOF marker not found`. No PDF was extracted, no file was added under `data/contracts/`, and ingestion was not run on it.
- **Clause scope:** The indexed text includes a template term/duration, rent, termination, and parties' obligations. Clause 6 states the lease period as “_____ years” (blank). Rent and security/deposit values must be treated as blank unless specified in their fields. The format has a security-deposit clause and termination provisions, but no completed tenant-specific values.
- **Reproduction:** The supplied legacy URL currently redirects to the MHA host and returns 404 for this path. The current DCPW tender listing is https://dcpw.mha.gov.in/pages/tender. If the historical document is restored there or a working archive URL is found, download it, confirm the response starts with `%PDF-`, inspect all 29 pages, and extract pages 24–28 (1-based) before using it.

## IGNOU Standard Lease Agreement template

- **Source:** Indira Gandhi National Open University (IGNOU), [official tender PDF](https://www.ignou.ac.in/viewFile/RSD/notification/E-tender-GeM-Bidding.pdf).
- **Dataset type:** Government office building lease agreement template in an IGNOU Regional Centre Nagpur tender. This is not a completed residential rental contract.
- **Source document:** 17 pages total. The annexure section's page labeled “Page 10 of 10” is PDF page 17 (1-based, page index 16), headed “Annexure-VIII — Standard Lease Agreement.”
- **Extracted file:** `data/contracts/ignou_standard_lease_agreement.pdf`, one page, extracted from source PDF page 17 (zero-based index 16).
- **Verification:** Source PDF downloaded as 472,038 bytes. `pypdf` opened it and reported 17 pages. Extracted PDF opened as one page and returned 4,606 characters of text, including the Annexure VIII title and clauses 1–11.
- **Template values and clauses:** Clause 3 specifies a three-year term, while commencement date and related particulars remain blank. Clause 4's monthly rent is blank. Clause 8 assigns regular civil/electrical and building-service maintenance to the lessor. Clauses 2, 5–9 and 11 describe use, payment, utility, maintenance and tax responsibilities. Clause 11 provides for disputes to be settled by a sole arbitrator appointed by IGNOU. The template contains blank lessor, premises, date, carpet-area and rent fields. It does not state a specific security deposit amount in the extracted page.
- **Ingestion and retrieval:** Existing PDF page extraction and chunk/document creation succeeded on the extracted file, producing one page and eight chunks at test settings. BM25-only `retrieve()` was run from a temporary manifest for duration, rent, maintenance, lessor obligations and arbitration queries. Each returned a hit, but the local fallback repeatedly ranked the same first chunk, so clause-specific retrieval quality is not demonstrated. Dense hits were 0. Ollama/Chroma ingestion and answer generation were not tested because their packages/service are unavailable.
- **Offline demo status (2026-12-18):** `ingest_pdf()` now saves the BM25 manifest without requiring vector packages. Default chunk settings are 120 words with 20 words overlap. On this PDF it produced one page and eight chunks. Extractive answer checks returned the term clause (three years, with blank commencement date), rent clause (blank monthly amount), lessor maintenance clause, lessor obligation passages, and sole-arbitrator clause, all with source/page/chunk metadata. A security deposit query explicitly returned not specified. Dense retrieval and LLM generation were not used.
- **License:** This is an official government tender document. No explicit reuse license was identified in the source PDF during this task. Source attribution is provided; reuse terms should be checked with IGNOU before redistribution beyond this project context.
