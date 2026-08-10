from sentence_transformers import SentenceTransformer


model = None


def _get_model() -> SentenceTransformer:
    """Load the embedding model on first use, keeping API startup fast."""
    global model
    if model is None:
        model = SentenceTransformer("all-MiniLM-L6-v2")
    return model


def create_embedding(text: str):
    """
    Convert text into an embedding vector.
    """
    embedding = _get_model().encode(text)

    return embedding
