# 🧠 DocuMind-AI

> **Understand Any Document. Simplify Complex Information.**

DocuMind-AI is an intelligent, high-accessibility document understanding platform designed to deconstruct dense, complex paperwork—such as legal agreements, hospital discharge instructions, insurance policies, and financial statements—into clear, accessible plain language while strictly preserving original meaning, dates, numerical values, and critical warnings.

---

## 📌 Problem Statement

Individuals and professionals frequently face critical documents written in inaccessible, convoluted prose. Standard general-purpose AI summarizers often hallucinate facts, dangerously round off monetary penalties, omit statutory deadlines, or fail completely when handling scanned physical paperwork or mobile snapshots.

Misunderstanding such documents leads to:
- Overlooked financial obligations, late penalties, or cancellation fees.
- Critical health risks from missed medication schedules or contraindications.
- Legal vulnerabilities from ambiguous interpretations of contracts.

---

## 💡 Solution & Key Features

DocuMind-AI combines hybrid document extraction, computer vision preprocessing, and dual-mode cognitive understanding:

- **📤 Multi-Format Ingestion:** Drag-and-drop support for `.pdf`, `.txt`, `.png`, `.jpg`, `.jpeg`, `.tiff`, and `.bmp` (up to 25 MB).
- **📑 Hybrid PDF & OCR Extraction:**
  - Fast native digital text extraction via pure-Python `pypdf`.
  - Automatic scanned-page detection and OCR routing via local **Tesseract OCR 5.x**.
  - Advanced **Pillow image preprocessing** (grayscale conversion, contrast enhancement, alpha flattening, and auto-rescaling).
- **💡 Plain-English Simplification:** Translates dense clauses into 8th-grade reading level without omitting legal or medical nuance.
- **⚠️ Strict Numerical & Condition Fidelity:** Verbatim extraction of monetary figures, deadlines, percentages, penalties, and restrictive conditions (`must`, `shall`, `prohibited`).
- **📖 Jargon Buster Glossary:** Automatically pairs technical, legal, and medical terminology with plain-language explanations.
- **✅ Actionable Checklist:** Extracts concrete next steps and mandatory duties.
- **⚙️ 100% Offline Resilience:** Deterministic heuristic engine ensures the application remains functional even without an internet connection or API key.
- **📥 Dual Export Handlers:** One-click download of the complete analysis report as formatted Markdown (`.md`) or structured JSON (`.json`).

---

## 🏗️ System Architecture

DocuMind-AI adheres to a decoupled Clean Architecture pattern separating ingestion, extraction, text sanitization, cognitive understanding, and presentation:

```mermaid
flowchart TD
    User(["👤 User"]) --> UI["💻 Streamlit Web Application (app.py)"]
    UI --> Upload["📤 File Ingestion (.pdf, .txt, .png, .jpg)"]
    
    Upload --> Router["⚙️ ExtractionPipeline (documind/pipeline.py)"]
    Router --> CheckFormat{"Document Type"}
    
    CheckFormat -- "Digital PDF" --> PyPdf["📑 pypdf Parser"]
    CheckFormat -- "Image / Scan" --> ImgPrep["🖼️ Pillow Preprocessor"]
    ImgPrep --> Tesseract["👁️ Tesseract OCR 5.x"]
    CheckFormat -- "Plain Text" --> TextRead["📝 Text Normalizer"]
    
    PyPdf -- "Scanned Page Fallback" --> ImgPrep
    
    PyPdf --> Sanitizer["🧹 TextCleaner & Sanitizer"]
    Tesseract --> Sanitizer
    TextRead --> Sanitizer
    
    Sanitizer --> Service["🤖 DocumentUnderstandingService (documind/ai/service.py)"]
    
    Service --> CheckAPI{"Gemini API Key?"}
    CheckAPI -- "Configured & Online" --> GeminiAPI["☁️ Google Gemini REST API"]
    CheckAPI -- "Unset or Offline" --> OfflineEngine["⚙️ Deterministic Fallback Engine"]
    GeminiAPI -- "Network Error / Timeout" --> OfflineEngine
    
    GeminiAPI --> Models["📊 Pydantic Schema Validation (DocuMindAnalysis)"]
    OfflineEngine --> Models
    
    Models --> Display["🖥️ Interactive Dual-View Results & Export"]
    Display --> User
```

---

## 🛠️ Technology Stack

| Component | Technology | Version | Purpose |
|---|---|---|---|
| **Runtime** | Python | 3.14.2 (Windows x64) | Primary application runtime |
| **Presentation** | Streamlit | 1.64.0 | Interactive web interface |
| **Data Validation** | Pydantic | 2.14.2 | Strict schema contracts and JSON validation |
| **Digital PDF** | pypdf | 6.19.0 | Pure-Python PDF parsing & image extraction |
| **Image Processing**| Pillow | 12.3.0 | Grayscale, contrast boost & OCR scaling |
| **OCR Engine** | Tesseract OCR | 5.4.0 (Native binary) | High-accuracy raster text recognition |
| **HTTP Client** | HTTPX | 0.28.1 | Asynchronous/Synchronous Gemini REST client |
| **AI Cognition** | Google Gemini API | v1beta | Semantic plain-English deconstruction |

---

## 📂 Project Directory Structure

```text
DocuMind-AI/
├── app.py                      # Primary Streamlit Web Application Entrypoint
├── PRD.md                      # Product Requirements Document
├── ARCHITECTURE.md             # System Architecture Documentation
├── architecture.mmd            # Mermaid Architecture Flowchart
├── TOOLS_AND_TECH_STACK.md     # Technology Stack Audit & Evaluation
├── PROJECT_PROGRESS.md         # Phase-by-Phase Progress & Regression Tracker
├── README.md                   # Complete Documentation & Usage Guide
├── .env.example                # Template Environment Secrets Configuration
├── .gitignore                  # Git Ignore Rules (.env and caches excluded)
│
├── documind/                   # Core Application Package
│   ├── __init__.py
│   ├── config.py               # Central Settings & Binary Discovery
│   ├── models.py               # Pydantic Data Contracts & Schemas
│   ├── pipeline.py             # Document Ingestion & Extraction Orchestrator
│   │
│   ├── extractors/             # Extraction Subsystem
│   │   ├── __init__.py
│   │   ├── base.py             # BaseExtractor Abstract Class
│   │   ├── pdf_extractor.py    # Hybrid pypdf Digital & Scanned PDF Extractor
│   │   ├── ocr_extractor.py    # Tesseract OCR Wrapper with Timeout Handling
│   │   └── text_extractor.py   # Multi-Encoding Plain Text Reader
│   │
│   ├── preprocessor/           # Preprocessing Subsystem
│   │   ├── __init__.py
│   │   ├── image_cleaner.py    # Pillow Contrast, Grayscale & Binarization
│   │   └── text_cleaner.py     # Whitespace, Line-Break & Hyphenation Cleaner
│   │
│   └── ai/                     # Cognitive Understanding Subsystem
│       ├── __init__.py
│       ├── prompts.py          # Cognitive Prompts & System Instructions
│       ├── llm_client.py       # Gemini API REST Client with Error Handling
│       ├── fallback_engine.py  # Deterministic Heuristic Offline Parser
│       └── service.py          # Unified Understanding Service with Failover
│
├── samples/                    # Built-in Evaluation Fixtures
│   ├── sample_contract.txt     # Commercial Office Lease Agreement
│   ├── sample_discharge_summary.txt # Hospital Discharge & Medication Directives
│   └── sample_receipt.png      # High-Resolution Synthetic Medical Clinic Receipt
│
└── tests/                      # Automated Regression Test Suite
    ├── __init__.py
    ├── test_extractors.py      # PDF, OCR, Image & Text Cleaner Unit Tests
    ├── test_pipeline.py        # File Validation & Routing Tests
    ├── test_ai.py              # Prompt, Fallback & Mocked Gemini Tests
    ├── test_ui.py              # Export Handlers & Sample Loading Tests
    └── test_e2e.py             # Full End-to-End Workflow Integration Tests
```

---

## ⚡ Installation & Setup

### Prerequisites
- Windows 10/11 x64
- Python 3.10+ (Tested on Python 3.14.2)
- Tesseract OCR 5.x installed at `C:\Program Files\Tesseract-OCR\tesseract.exe` (or in system `PATH`).

### 1. Clone the Repository
```powershell
git clone https://github.com/your-username/DocuMind-AI.git
cd DocuMind-AI
```

### 2. Configure Environment (Optional)
Copy the example configuration file:
```powershell
Copy-Item .env.example .env
```
Edit `.env` to configure your optional Google Gemini API key:
```ini
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```
*(Note: If no API key is provided, the application automatically runs in Offline Heuristic Mode).*

---

## 🚀 Running the Application

Launch the Streamlit web application with:

```powershell
python -m streamlit run app.py
```

Open your browser to:
- **Local URL:** `http://localhost:8501`

---

## 🧪 Running Automated Tests

Run the full automated test suite (49 unit, integration, and E2E tests):

```powershell
python -m unittest discover tests
```

*Expected output: `Ran 49 tests in ~6s ... OK` (100% pass rate, zero external paid API calls).*

---

## 📋 Example User Workflow

1. **Launch Web UI:** Run `python -m streamlit run app.py`.
2. **Select Document:** Click one of the 1-click sample buttons (e.g., *📄 Commercial Lease Contract*) or drag-and-drop your own PDF/image.
3. **Analyze:** Click **"🚀 Understand Document"**.
4. **Inspect Results:**
   - Review the **Executive Overview** for quick orientation.
   - Read the **Plain-English Breakdown** for simplified clauses.
   - Check **Numbers & Warnings** for color-coded financial amounts (💵), deadlines (⏰), and penalties (⚠️).
   - Consult the **Jargon Buster** for clear definitions of domain terms.
   - Execute the **Action Checklist** for concrete next steps.
5. **Audit:** Expand **"🔍 View Original Extracted Text"** to verify source integrity.
6. **Export:** Click **"📥 Download Analysis as Markdown"** or **"📥 Download Analysis as JSON"** to save your report.

---

## ⚠️ Known Limitations & Disclaimers

- **Offline Heuristic Mode:** In offline mode, document simplification is performed using rule-based regular expressions and dictionary matching. While numbers, dates, and glossary terms are extracted with precision, narrative fluency is superior when using the online Gemini LLM.
- **Image Scan Quality:** OCR accuracy is dependent on source image clarity, resolution, and lighting. Low-contrast or heavily blurred camera images may yield partial text.
- **Audit Verification:** Users should cross-reference extracted summaries against the original document text available in the audit view.
- **Legal/Medical/Financial Disclaimer:** DocuMind-AI is an automated reading aid and comprehension assistant. It does not provide legal advice, medical diagnosis, or financial counsel. Consult a qualified professional for binding interpretations.

## Rental Lease & Contract Clause Auditor (RAG capstone)

The repository now includes an offline lease auditing application alongside the original DocuMind document understanding app. The currently verified demo uses BM25 retrieval and extractive answers. Ollama, dense Chroma retrieval and generated answers are optional future components and have not been verified in this environment.

### RAG structure

```text
src/config.py              RAG and Ollama settings
src/prompts.py             Grounded lease auditor instructions
src/rag/ingest.py          PDF extraction, chunks, embeddings and persistence
src/rag/retriever.py       BM25 + dense retrieval and cited answers
src/app.py                 Streamlit lease demo
data/sample_queries.json   Example questions
eval/dataset.json          Curated deterministic evaluation cases
eval/run_eval.py           Local retrieval and evidence evaluation
eval/failure_case.md       Evaluation failure report
docs/langfuse_traces/      Reserved for genuine trace evidence
```

### Run the lease auditor

Install dependencies with `python -m pip install -r requirements.txt`. Install and start Ollama, then fetch the configured models:

```powershell
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

Copy `.env.example` to `.env`, configure optional Langfuse settings, then run `python -m streamlit run src/app.py`. Upload a PDF, choose **Ingest and index PDF**, then ask a question. The existing general purpose app remains available with `python -m streamlit run app.py`.

Run deterministic sample lease retrieval evaluation with `python eval/run_eval.py`. It prints actual results and writes an ignored `eval/last_results.json`. The evaluation is environment-specific and must be run before reporting a score.

Langfuse is optional. Set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST`. Missing credentials or package are reported by the demo. The folder `docs/langfuse_traces/` is reserved for authentic trace evidence.

**Demonstration video:** [10-minute demonstration link placeholder]

The fixture `samples/sample_contract.txt` is the reproducible sample lease. It omits security deposit refund terms and rent escalation terms, which are included as missing-information evaluation cases.

### Existing application

The React/Express stack mentioned in the assignment was not present in this checkout. The existing Python Streamlit application, Gemini integration, offline fallback, extraction code, documentation and tests have been retained.

## Capstone dataset and demo status

The selected RAG track is the Rental Lease & Contract Clause Auditor. The existing RAG pipeline combines BM25 keyword search with Ollama embeddings persisted in Chroma, then sends retrieved excerpts to Ollama Qwen3:4B with an 8192 token context. Langfuse callbacks are optional.

CUAD v1 is the public source considered for example contract PDFs. The Atticus Project describes it as 510 commercial contracts with 41 attorney-annotated clause types under CC BY 4.0. The Hugging Face PDF mirror contains 509 PDF records. These are commercial agreements, not residential lease agreements. See [dataset provenance, license, and reproducible download instructions](data/dataset_info.md). No actual CUAD PDF was downloaded in this environment. The mirror uses a large Parquet shard and requests timed out. Do not describe its contents as residential leases.

### Structure and installation

```text
src/config.py, src/prompts.py       RAG configuration and system prompt
src/rag/ingest.py                   PDF extraction, chunks, embeddings, persistence
src/rag/retriever.py                BM25 and dense retrieval, cited response generation
src/app.py                          Lease auditor Streamlit demo
data/sample_queries.json            Existing example questions
data/dataset_info.md                Dataset provenance and download notes
eval/dataset.json                   Existing 12 case evaluation set
eval/run_eval.py                    Deterministic retrieval/evidence checks
eval/failure_case.md                Observed failure and correction
```

Install with `python -m pip install -r requirements.txt`, install Ollama, then run:

```powershell
ollama pull qwen3:4b
ollama pull nomic-embed-text
python -m streamlit run src/app.py
```

Upload a PDF in the app, select **Ingest and index PDF**, and ask a question. The existing general purpose document app still launches with `python -m streamlit run app.py`. For local ingestion without the UI, call `ingest_pdf(pdf_bytes, filename)` from `src.rag.ingest`. The evaluation command is `python eval/run_eval.py`.

Configure optional Langfuse variables `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST` in the process environment. With missing credentials the app reports that Langfuse is not configured. No trace evidence is included because no Langfuse run was verified.

### Validation recorded

The initial RAG implementation run recorded 12/12 deterministic evaluation cases passing, 53 existing Python unit tests passing, Python compilation/import checks passing, and the new Streamlit process starting. These runs predate the current dataset documentation update. PDF extraction and vector ingestion of a public CUAD sample have not been tested because no PDF was downloaded and Ollama/`langchain-ollama`/`langchain-chroma` are unavailable here. See [evaluation notes](eval/failure_case.md).

**10-minute demonstration video:** [link placeholder]

## Government lease template demonstration source

The additional requested source is the DCPW / Ministry of Home Affairs Government of India tender PDF at [dcpw.gov.in/tenderdoc/tenderdoc.pdf](https://dcpw.gov.in/tenderdoc/tenderdoc.pdf). The indexed document is a tender for office premises hiring and contains “Annexure VII — Format for Standard Lease Agreement.” Indexed page text places that annexure on pages 24–28 of a 29-page PDF (1-based page numbering). This is a government lease agreement template inside an office-premises tender. It is not a completed residential rental contract.

The PDF binary could not be retrieved. The supplied URL redirects to `dcpw.mha.gov.in`, where the path returns HTTP 404 and an HTML response. A 281,814-byte temporary response began with `<!DOCTYPE html>` and was rejected by `pypdf` as an invalid PDF. No annexure PDF was extracted into `data/contracts/`, and no extraction or ingestion run was performed on the source. The page identification above comes from the web-indexed PDF text. Details, actual blank fields, and reproducible status are recorded in [data/dataset_info.md](data/dataset_info.md). Do not treat the generic duration or rent fields as filled values. One indexed clause shows the lease duration as “_____ years.”

Current verification results are the deterministic evaluator at 12/12 and the existing Python suite at 53 passing tests. These validate the current local fixture and tests only. They do not verify extraction or ingestion of the inaccessible government PDF, Ollama model generation, dense retrieval, or Langfuse traces.

### IGNOU lease template demonstration file

The official [IGNOU E-tender GeM Bidding PDF](https://www.ignou.ac.in/viewFile/RSD/notification/E-tender-GeM-Bidding.pdf) downloaded successfully (472,038 bytes). It has 17 pages. The final page is labeled “Page 10 of 10” and contains “Annexure-VIII — Standard Lease Agreement.” I extracted source page 17 (1-based, index 16) into `data/contracts/ignou_standard_lease_agreement.pdf`. The extracted one-page PDF opens and yields 4,606 text characters.

This is a government office building lease template within a tender, not a completed residential lease. Clause 3 specifies a three-year term but commencement details are blank. Clause 4 leaves monthly rent blank. Clause 8 assigns building maintenance to the lessor. Clause 11 specifies sole arbitration by an IGNOU-appointed arbitrator. The agreement has unfilled lessor identity, property, date, carpet-area, and rent fields, and gives no specific security deposit amount. Full source details are in [data/dataset_info.md](data/dataset_info.md).

The existing extraction/chunk path processed the PDF as one page and produced eight chunks. BM25 fallback retrieval returned hits for the five tested topics, but repeatedly ranked the same first chunk, so relevant clause ranking was not reliably verified. Dense search returned zero hits. Ollama-backed vector indexing, generated answers, and Langfuse were not verified.

Latest regression runs after adding this file: `python eval/run_eval.py` passed 12/12, and `python -m unittest discover tests` passed 53 tests. The new PDF was not used to alter the existing evaluation set.

## Offline lease auditor mode

The current demo runs as **Offline Demo — BM25 Retrieval**. It reads PDFs with the existing `pypdf` extraction path, saves a local BM25 document manifest, and returns passages directly from the lease. The answer is extractive and includes source filename, PDF page and chunk ID when a passage is found. Template placeholders are identified as unfilled. When no matching evidence is retrieved, the demo states that the information is not specified in the retrieved passages.

No model download or large dependency installation is needed. Use the Python environment that already runs DocuMind, then launch the demo from the repository root with:

```powershell
python -m streamlit run src/app.py
```

Upload `data/contracts/ignou_standard_lease_agreement.pdf`, click **Ingest and index PDF**, then ask a question. The default chunk settings are 120 words with 20 words of overlap. The BM25 manifest is saved under `.rag_index/` unless `RAG_INDEX_DIR` is configured. The existing PDF extraction and offline BM25 retrieval/extractive answer path have been run locally. Existing Gemini functionality in the original app remains available through `python -m streamlit run app.py`.

The offline UI explains that local LLM generation is unavailable because models are not installed, dense retrieval is unavailable because embeddings are not configured, and answers are extracted from retrieved passages. Ollama, Chroma vector indexing, dense retrieval, Qwen answer generation, hybrid ranking and Langfuse traces are not verified in this environment. `requirements.txt` lists optional model/vector packages, but they are not required for this BM25-only demo.

Evaluation commands:

```powershell
python eval/run_eval.py
python -m unittest discover tests
```

The existing 12-case evaluation remains unchanged. Focused offline answer tests cover verbatim extraction, citations, blank fields, and missing information. The IGNOU file is a government office lease template rather than a completed residential contract. The example contains a three-year duration clause, blank monthly rent and property/date fields, maintenance duties for the lessor, and arbitration by a sole arbitrator appointed by IGNOU. It does not specify a security deposit amount. Retrieved text quality is limited by PDF text extraction and BM25 keyword matching. The evaluator is deterministic and does not assess generated answers because no generator is used in offline mode.

**10-minute demonstration video:** [link placeholder]
