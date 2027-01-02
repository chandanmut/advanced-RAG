"""Parse PDF text blocks for the Advanced RAG ingestion pipeline.

This module uses PyMuPDF to read text in visual block order, assign a lightweight
line kind, and return source-traceable dictionaries.  It is an ingestion baseline:
font geometry and table-aware extraction may require a separate layout stage.
"""

from pathlib import Path
from typing import List
import re
import logging

# Configure module-wide logging for command-line ingestion runs.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s")

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = ROOT / "data" / "input" / "pdfs"

def classify_line(text: str) -> str:
    """Classify one extracted text block using conservative text heuristics.

    Classification priority is tables, bullet lists, numbered lists, short
    title-case/uppercase headings, and finally paragraphs.  These rules operate
    on plain text; they do not infer layout from font size or page coordinates.

    Args:
        text: Text block to classify. Surrounding whitespace is ignored.

    Returns:
        One of ``"table"``, ``"list_item"``, ``"numbered_list_item"``,
        ``"heading"``, or ``"paragraph"``.

    Examples:
        ``"Quarterly Report"`` is usually classified as a heading, while a
        normal full sentence is classified as a paragraph.
    """
    text = text.strip()
    if not text:
        return "paragraph"

    if text.count("|") > 1 or "\t" in text:
        return "table"
    if re.match(r"^\s*[-*•]\s+", text):
        return 'list_item'
    elif re.match(r'^\s*\d+\.\s+', text):
        return 'numbered_list_item'

    words = text.split()
    title_words = [
        word.strip(",:;")
        for word in words
    ]
    is_title_case = bool(title_words) and all(
        word and word[0].isupper()
        for word in title_words
    )
    is_uppercase = bool(words) and all(word.upper() == word for word in words)
    if len(words) <= 10 and (is_title_case or is_uppercase):
        return 'heading'
    return 'paragraph'

def parse_pdf(pdf_path: Path) -> List[dict]:
    """Extract non-empty, sorted text blocks from one PDF.

    PyMuPDF block tuples contain coordinates, text, block type, and block number.
    This function reads tuple element 4, which is text for text blocks, strips
    surrounding whitespace, and creates one record for every remaining block.

    Args:
        pdf_path: Path to an existing PDF file.

    Returns:
        A list of dictionaries containing ``source``, ``page``, ``block``,
        ``kind``, and ``text``. Page numbering starts at 1 and block numbering
        starts at 1 within each page.

    Raises:
        FileNotFoundError: If ``pdf_path`` does not refer to an existing file.
        RuntimeError: If the optional ``pymupdf`` package is not installed.
        pymupdf.FileNotFoundError: If the PDF cannot be opened by PyMuPDF.

    Notes:
        Blocks are sorted by PyMuPDF and not merged across pages or columns.
        Image-only blocks and non-string block payloads are ignored.
    """
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    try:
        import pymupdf as fitz  # PyMuPDF
    except ImportError as exc:
        raise RuntimeError(
            "PyMuPDF (fitz) is not installed. Install it with 'pip install pymupdf'."
        ) from exc

    with fitz.open(str(pdf_path)) as doc:
        records = []
        for page_num, page in enumerate(doc, start=1):
            blocks = page.get_text("blocks", sort=True)
            for block_num, block in enumerate(blocks, start=1):
                raw_text = block[4]
                if not isinstance(raw_text, str):
                    continue
                text = raw_text.strip()
                if text:  # Only process non-empty blocks
                    kind = classify_line(text)
                    record = {
                        "source": pdf_path.name,
                        "page": page_num,
                        "block": block_num,
                        "kind": kind,
                        "text": text
                    }
                    records.append(record)
        return records

def main():
    """Parse every PDF directly under ``PDF_DIR`` in filename order.

    Missing directories and directories with no PDFs are reported as warnings or
    errors and do not raise. Each file independently reports its record count;
    file-level failures are logged without preventing the remaining PDFs from
    running.

    Raises:
        None: Expected file-level and directory-level failures are logged.
    """
    if not PDF_DIR.exists():
        logging.error(f"PDF directory does not exist: {PDF_DIR}")
        return

    pdf_files = list(PDF_DIR.glob("*.pdf"))
    if not pdf_files:
        logging.warning(f"No PDF files found in directory: {PDF_DIR}")
        return

    for pdf_file in pdf_files:
        logging.info(f"Parsing PDF: {pdf_file}")
        try:
            records = parse_pdf(pdf_file)
            logging.info(f"Extracted {len(records)} records from {pdf_file.name}")
            for record in records:
                logging.debug(record)
        except (FileNotFoundError, RuntimeError, OSError) as exc:
            logging.error("Failed to parse PDF %s: %s", pdf_file, exc)


if __name__ == "__main__":
    main()

















        









