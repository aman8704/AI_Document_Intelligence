from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


model = SentenceTransformer("all-MiniLM-L6-v2")


sentences = [
    "What was Amazon's revenue?",
    "How much money did Amazon make?",
    "What is the capital of France?"
]


embeddings = model.encode(sentences)

similarity = cosine_similarity(
    [embeddings[0]],
    embeddings[1:]
)

print(similarity)