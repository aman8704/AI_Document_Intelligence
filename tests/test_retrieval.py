from app.retrieval.retriever import retrieve_documents
from app.retrieval.vector_store import client, COLLECTION_NAME


# Check collection
collection_info = client.get_collection(COLLECTION_NAME)

print("Collection:", COLLECTION_NAME)
print("Points stored:", collection_info.points_count)


# Search
query = "What is this document about?"

results = retrieve_documents(
    query,
    top_k=3
)

print("\nNumber of retrieved documents:", len(results))

for result in results:
    print("\nScore:", result.score)
    print("Text:", result.payload["text"][:500])
    print("-" * 80)