from pathlib import Path
import re
from uuid import uuid4

from app.config import DATA_DIR
from app.ingestion.chunker import create_chunks
from app.ingestion.embedder import create_embedding
from app.ingestion.loader import load_pdf
from app.retrieval.vector_store import add_document_chunks, create_collection


class DocumentProcessingError(Exception):
    """A safe, user-facing document processing error."""


def index_pdf(filename: str, content: bytes) -> int:
    """Save, extract, embed, and index one PDF using the existing RAG pipeline."""
    if not content:
        raise DocumentProcessingError("The uploaded PDF is empty.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    safe_filename = Path(filename).name
    if not safe_filename.lower().endswith(".pdf"):
        raise DocumentProcessingError("Only PDF files can be uploaded.")

    # Prefix avoids overwriting a user's earlier upload with the same filename.
    saved_path = DATA_DIR / f"{uuid4().hex}_{safe_filename}"
    try:
        saved_path.write_bytes(content)
        text = load_pdf(str(saved_path))
    except Exception as exc:
        raise DocumentProcessingError("Could not read this PDF.") from exc

    if not text.strip():
        raise DocumentProcessingError("This PDF does not contain extractable text.")

    chunks = [chunk for chunk in create_chunks(text) if chunk.strip()]
    if not chunks:
        raise DocumentProcessingError("No text chunks could be created from this PDF.")

    try:
        embeddings = [create_embedding(chunk) for chunk in chunks]
        create_collection(vector_size=len(embeddings[0]))
        add_document_chunks(chunks, embeddings, filename=safe_filename)
    except Exception as exc:
        raise DocumentProcessingError("Could not create and store document embeddings.") from exc
    return len(chunks)
