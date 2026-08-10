from app.ingestion.loader import load_pdf
from app.ingestion.chunker import create_chunks
from app.ingestion.embedder import create_embedding

from app.retrieval.vector_store import (
    create_collection,
    add_document_chunks,
)


pdf_path = "data/document.pdf"


# 1. Load PDF
text = load_pdf(pdf_path)

print("Text loaded")


# 2. Create chunks
chunks = create_chunks(text)

print("Number of chunks:", len(chunks))


# 3. Create embeddings
embeddings = [
    create_embedding(chunk)
    for chunk in chunks
]

print("Embeddings created")


# 4. Create Qdrant collection
create_collection()

print("Collection created")


# 5. Store chunks
add_document_chunks(
    chunks,
    embeddings
)

print("Chunks stored successfully")