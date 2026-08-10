import pymupdf


def load_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    document = pymupdf.open(file_path)
    try:
        return "".join(page.get_text() for page in document).strip()
    finally:
        document.close()
