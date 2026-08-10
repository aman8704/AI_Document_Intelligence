from app.ingestion.embedder import create_embedding


text = "Amazon generated significant revenue from AWS."

embedding = create_embedding(text)

print("Embedding type:", type(embedding))
print("Embedding dimensions:", len(embedding))
print("First 10 values:", embedding[:10])
