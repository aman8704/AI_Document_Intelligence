from app.ingestion.embedder import create_embedding
from app.retrieval.vector_store import client, COLLECTION_NAME
from app.retrieval.vector_store import collection_has_documents


def retrieve_documents(
    query: str,
    top_k: int = 3
):
    """
    Retrieve the most relevant document chunks
    for a user query.
    """

    if not collection_has_documents():
        return []

    query_embedding = create_embedding(query)

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=top_k,
        with_payload=True,
    )

    return results.points
