"""Clean plain text before it enters a retrieval pipeline.

The module normalizes whitespace and applies conservative redaction patterns for
commonly sensitive identifiers. Redaction is best-effort and is not a substitute
for a company-approved privacy or compliance review.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]

def clean_text(text: str) -> str:
    """Normalize text and redact common sensitive identifier formats.

    Processing is deliberately deterministic: unsupported punctuation is
    removed, whitespace is collapsed, email addresses and phone numbers are
    replaced with placeholders, and common credit-card/SSN patterns are masked.
    Unicode word characters are retained where ``re`` recognizes them.

    Args:
        text: Raw document text. Passing ``None`` or a non-string value is not
            supported and raises ``TypeError`` from the regular-expression layer.

    Returns:
        A cleaned string with ordinary whitespace and text redaction markers.

    Notes:
        This function does not detect names, addresses, API keys, passwords,
        free-form account identifiers, or every possible phone/card format.
        Apply domain-specific secret detection before storing or embedding.
    """
    # Mask common personal-contact identifiers.
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[REDACTED_EMAIL]", text)
    text = re.sub(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b", "[REDACTED_PHONE]", text)

    # Mask the supported card and SSN-shaped patterns.
    confidential_patterns = [
        r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",
        r"\b\d{3}-\d{2}-\d{4}\b"
    ]

    for pattern in confidential_patterns:
        text = re.sub(pattern, "[REDACTED]", text)

    # Remove punctuation that is unlikely to carry useful retrieval meaning.
    text = re.sub(r"[^\w\s.,;:!?()\-]", "", text)

    # Convert tabs, line breaks, and repeated spaces to single spaces.
    text = re.sub(r"\s+", " ", text).strip()

    return text

def main():
    """Load the default raw-text file, clean it, and write the output file.

    The input is ``data/input/raw_text.txt`` and the output is
    ``data/output/cleaned_text.txt``. The output directory is created if needed.
    A missing input file is reported as a ``FileNotFoundError`` to the caller.

    Returns:
        ``None`` after successful processing.

    Raises:
        FileNotFoundError: If ``data/input/raw_text.txt`` does not exist.
        OSError: If input cannot be read or output cannot be written.
    """
    input_path = ROOT / "data" / "input" / "raw_text.txt"
    output_path = ROOT / "data" / "output" / "cleaned_text.txt"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(input_path, 'r', encoding='utf-8') as infile:
        raw_text = infile.read()

    cleaned_text = clean_text(raw_text)

    with open(output_path, 'w', encoding='utf-8') as outfile:
        outfile.write(cleaned_text)


if __name__ == "__main__":
    main()


