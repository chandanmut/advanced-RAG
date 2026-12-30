"""Infer lightweight source and topic metadata for ingested documents.

Metadata is intentionally heuristic and deterministic. The module does not use
an external NLP model or perform semantic classification.
"""


from pathlib import Path
import re
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "data" / "input" / "documents"
FALLBACK = "This is a sample document text for metadata enrichment."

def infer_topics(text: str) -> list[str]:
    """Find configured topic phrases using case-insensitive whole-word matching.

    Args:
        text: Document text to inspect. It must be a string.

    Returns:
        A de-duplicated ordered list of matched known topics followed by matched
        broad topics. Matching uses regular-expression word boundaries.

    Notes:
        The known and broad topic lists are fixed implementation constants.
        This is keyword metadata, not model-based topic inference.
    """
    # Define a list of known topics
    known_topics = [
        "machine learning",
        "artificial intelligence",
        "data science",
        "natural language processing",
        "computer vision",
        "deep learning",
        "reinforcement learning",
        "neural networks",
        "big data",
        "cloud computing",
        "cybersecurity", "deployment", "cloud", "search", "api", "pricing"
    ]
    other_broad_topics = ["technology", "science", "engineering", "mathematics", "statistics", "programming", "software development"]   
    # Normalize the text to lowercase for case-insensitive matching
    text_lower = text.lower()

    # Find topics in the text
    found_topics = [topic for topic in known_topics if re.search(r'\b' + re.escape(topic) + r'\b', text_lower)]

    # Find broad topics in the text
    found_broad_topics = [topic for topic in other_broad_topics if re.search(r'\b' + re.escape(topic) + r'\b', text_lower)]

    # Combine found topics
    all_found_topics = found_topics + found_broad_topics

    return all_found_topics

def enrich(path: Path | None, text: str) -> dict:
    """Build a metadata dictionary for a file-backed or inline document.

    Args:
        path: Source file path, or ``None`` when describing inline fallback text.
        text: The text used to infer topic metadata.

    Returns:
        A dictionary containing ``modified_date``, ``size``, ``name``,
        ``suffix``, and ``topics``. File values are ``None`` for inline text.

    Raises:
        OSError: If a provided path cannot be statted.
        TypeError: If ``text`` is not a string.
    """
    if path:
        stat = path.stat()
        modified_date = datetime.fromtimestamp(
            stat.st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S")
        name = path.name
        suffix = path.suffix
        size = stat.st_size
    else:
        modified_date = None
        size = None
        name = None
        suffix = None

    topics = infer_topics(text)

    return {
        "modified_date": modified_date,
        "size": size,
        "name": name,
        "suffix": suffix,
        "topics": topics
    }


def main():
    """Log metadata for the first Markdown or text document in the input folder.

    If no supported document exists, ``FALLBACK`` text is enriched as an inline
    source and the source fields ``name`` and ``suffix`` are ``None``.
    """
    files = sorted([*DOC_DIR.glob("*.md"), *DOC_DIR.glob("*.txt")])
    path = files[0] if files else None
    text = path.read_text(encoding = "utf-8", errors = "ignore") if path else FALLBACK
    metadata = enrich(path, text)
    logging.info(f"Metadata: {metadata}")
    for key, value in metadata.items():
        logging.info(f"{key}: {value}")

if __name__ == "__main__":
    main()

