from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from app.config import QDRANT_PATH


COLLECTION_NAME = "documents"

client = QdrantClient(path=str(QDRANT_PATH))


def create_collection(vector_size: int = 384):
    """
    Create a Qdrant collection for document embeddings.
    """

    collections = client.get_collections().collections

    existing_collections = [
        collection.name for collection in collections
    ]

    if COLLECTION_NAME not in existing_collections:

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )


def add_document_chunks(chunks, embeddings, filename: str | None = None):
    """
    Store document chunks and their embeddings in Qdrant.
    """

    points = []

    for index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):

        point = PointStruct(
            id=str(uuid4()),
            vector=embedding.tolist(),
            payload={
                "text": chunk,
                "filename": filename or "Unknown document",
            }
        )

        points.append(point)

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )


def collection_has_documents() -> bool:
    """Return whether the local collection exists and contains points."""
    try:
        return client.get_collection(COLLECTION_NAME).points_count > 0
    except Exception:
        return False


def list_documents() -> list[str]:
    """List distinct source filenames preserved in point payloads."""
    if not collection_has_documents():
        return []
    records, _ = client.scroll(
        collection_name=COLLECTION_NAME,
        limit=10_000,
        with_payload=["filename"],
        with_vectors=False,
    )
    return sorted({record.payload.get("filename", "Unknown document") for record in records})


def clear_documents() -> None:
    """Delete indexed vectors only; uploaded source PDFs remain untouched."""
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    create_collection()
