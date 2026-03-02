"""Document parsing for PDF and DOCX files."""

from pathlib import Path

import fitz  # PyMuPDF
from docx import Document as DocxDocument


def parse_pdf(file_path: Path) -> tuple[str, int]:
    """Extract text from a PDF file.

    Returns (text, page_count).
    """
    doc = fitz.open(str(file_path))
    pages = []
    for page in doc:
        pages.append(page.get_text())
    page_count = len(pages)
    doc.close()
    return "\n\n".join(pages), page_count


def parse_docx(file_path: Path) -> tuple[str, int]:
    """Extract text from a DOCX file.

    Returns (text, estimated_page_count).
    """
    doc = DocxDocument(str(file_path))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    text = "\n\n".join(paragraphs)
    # Rough page estimate: ~3000 chars per page
    page_count = max(1, len(text) // 3000)
    return text, page_count


def parse_document(file_path: str, file_type: str) -> tuple[str, int]:
    """Route to the appropriate parser based on file type.

    Returns (text, page_count).
    """
    path = Path(file_path)
    if file_type == "pdf":
        return parse_pdf(path)
    elif file_type == "docx":
        return parse_docx(path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")
