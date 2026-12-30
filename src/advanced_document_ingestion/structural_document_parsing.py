"""Parse Markdown documents into heading-aware structural sections.

A section begins at a heading, includes following body lines, and receives a
heading-path string such as ``"NovaFlow > Deployment"``.
"""

from pathlib import Path
import sys
import re

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

DOC_DIR = ROOT / "data" / "input" / "documents"

FALLBACK = """# NovaFlow
TechNova NovaFlow is a workflow automation platform.
## Deployment
NovaFlow runs in private cloud or on premises.
### Requirements
Deployments require Python 3.11 and a vector database.
## Security
Role-based access limits collections by team.
"""

def load_markdown() -> tuple[str, str]:
    """Load the default Markdown document or return a built-in fallback.

    Returns:
        A two-item tuple containing the document text and a source label.
        The source label is the existing filename or ``inline-technova.md`` for
        fallback text.
    """
    path = DOC_DIR / "products_and_pricing.md"
    if path.exists():
        return path.read_text(encoding = "utf-8", errors="ignore"), path.name
    return FALLBACK, "inline-technova.md"

def parse_sections(text: str) -> list[dict]:
    """Split Markdown into sections and attach each section's heading path.

    ATX-style headings are recognized only when one to six ``#`` characters
    are followed by whitespace. A heading closes the previous section and
    replaces its level and subsequent heading levels.

    Args:
        text: Markdown text to parse. Each line is kept as originally written
            when it is added to the body.

    Returns:
        A list of dictionaries with ``path`` and ``text`` fields. Empty sections
        without body text are omitted.
    """    
    headings: list[str] = []
    sections: list[dict] = []
    body: list[str] = []

    def emit() -> None:
        """Save the current section and clear its body"""
        content = "\n".join(body).strip()
        if content:
            sections.append({"path": " > ".join(headings) or "Document", "text": content})
        body.clear()


    for line in text.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading_match:
            emit()
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()
            headings = headings[: level - 1] + [title]

        else:
            body.append(line)
    emit()
    return sections

def main():
    """Load a Markdown source and print its emitted structural sections."""
    text, source = load_markdown()
    print(f"[load] ->> {source}")
    sections = parse_sections(text)
    print(f"[parse] emitted {len(sections)} structural sections.")
    for index, section in enumerate(sections, 1):
        preview = section["text"].replace("\n", " ")[:90]
        print(f"{index}. {section['path']}\n    {preview}")

if __name__=="__main__":
    main()