# Advanced RAG

A Python project for building an Advanced Retrieval-Augmented Generation (RAG)
document-ingestion pipeline.

The repository currently contains foundational modules for PDF parsing, Markdown
structural parsing, text cleaning, and metadata/topic enrichment. It is not yet a
complete retrieval or generation application.

## Repository layout

```text
advanced-RAG/
├── data/
│   ├── input/
│   │   ├── documents/
│   │   ├── images/
│   │   ├── pdfs/
│   │   ├── sample_data/
│   │   └── tables/
│   └── output/
├── src/
│   └── advanced_document_ingestion/
│       ├── advanced_pdf_parsing.py
│       ├── document_cleaning.py
│       ├── metadata_enrichment.py
│       ├── structural_document_parsing.py
│       └── __init.py
├── .gitignore
└── requirements.txt
```

The repository's `data/` directory is ignored by Git because it may contain source
documents, PDFs, generated output, personal information, or confidential material.

## Source modules

### PDF parsing

`advanced_pdf_parsing.py` uses PyMuPDF to extract sorted text blocks from PDF files.
It returns source-traceable records containing:

- Source filename
- Page number
- Block number
- Classified line kind
- Extracted text

Supported lightweight classifications include heading, paragraph, list item,
numbered list item, and table. Heading and table detection are heuristic and plain-
text based; layout-aware extraction is planned.

### Markdown structural parsing

`structural_document_parsing.py` reads an input Markdown file and emits section
records containing:

- A heading path, such as `NovaFlow > Deployment`
- The body text under that heading

If the configured document is absent, it uses a built-in NovaFlow example.

### Text cleaning

`document_cleaning.py` normalizes whitespace and applies best-effort redaction for:

- Email addresses
- US-style phone numbers
- Two supported credit-card-shaped patterns
- Two supported US SSN-shaped patterns

The cleaning module is not a complete privacy or compliance solution. Domain-specific
secret detection is required before storing or embedding sensitive documents.

### Metadata enrichment

`metadata_enrichment.py` adds lightweight metadata for file-backed documents or
inline text:

- Source name
- File suffix
- File size
- Last-modified date
- Keyword-inferred topics

Topic inference uses fixed keyword lists and whole-word matching. It does not use an
external NLP or embedding model.

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activation policy may require:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Run modules

Run all modules from the repository root:

```powershell
python src/advanced_document_ingestion/advanced_pdf_parsing.py
python src/advanced_document_ingestion/structural_document_parsing.py
python src/advanced_document_ingestion/document_cleaning.py
python src/advanced_document_ingestion/metadata_enrichment.py
```

Default input locations are:

- PDFs: `data/input/pdfs`
- Markdown: `data/input/documents`
- Raw text: `data/input/raw_text.txt`
- Metadata documents: `data/input/documents`

Default output location:

- Cleaned text: `data/output/cleaned_text.txt`

These directories and files are intentionally ignored by Git.

## Python usage

Example PDF usage:

```python
from pathlib import Path
from src.advanced_document_ingestion.advanced_pdf_parsing import parse_pdf

records = parse_pdf(Path("data/input/pdfs/example.pdf"))
for record in records:
    print(record["page"], record["kind"], record["text"][:100])
```

Example Markdown usage:

```python
from src.advanced_document_ingestion.structural_document_parsing import parse_sections

sections = parse_sections("# Guide\nIntroduction\n## Setup\nInstall the project.")
```

Example cleaning usage:

```python
from src.advanced_document_ingestion.document_cleaning import clean_text

safe_text = clean_text("Contact user@example.com or 555-123-4567")
```

## Current dependencies

Core dependencies declared in `requirements.txt`:

- LangChain
- LangChain Core
- PyMuPDF

Install them with:

```powershell
python -m pip install -r requirements.txt
```

## Validation

The project does not yet contain an automated test suite. As a basic syntax check:

```powershell
python -m compileall -q src
```

For a focused PDF check:

```powershell
python -c "from pathlib import Path; from src.advanced_document_ingestion.advanced_pdf_parsing import parse_pdf; print(len(parse_pdf(Path(r'data/input/pdfs/Advanced RAG.pdf'))))"
```

## Security and privacy

- Never commit credentials or API keys.
- Never place live secrets in source code or sample data.
- Use environment variables or an approved secret manager.
- Keep `.env` files and private keys out of Git.
- Review extracted PDFs and cleaning output for sensitive information.
- Apply document authorization before retrieval and generation.
- Do not treat the current redaction patterns as guaranteed PII removal.

The `.gitignore` excludes `data/`, environment files, private keys, credentials,
Python caches, virtual environments, logs, temporary files, and build output.

## Known limitations

- PDF headings and tables are heuristic.
- Reading order may differ from visual layout.
- Scanned PDFs require OCR.
- Tables may lose row/column structure with plain-text extraction.
- Topic metadata is keyword-based.
- Text redaction is not compliance-grade.
- Chunking, embeddings, vector storage, hybrid retrieval, reranking, citations,
  authorization, evaluation, and observability are not yet implemented.

## Planned RAG pipeline

```text
Source documents
  -> parse and clean
  -> enrich metadata
  -> chunk
  -> embed
  -> index vectors and metadata
  -> authorize and retrieve
  -> rerank
  -> generate grounded answer with citations
```
