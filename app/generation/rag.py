from app.retrieval.retriever import retrieve_documents
from app.generation.llm import generate_answer


def ask_question(question: str) -> str:

    # 1. Retrieve relevant chunks
    results = retrieve_documents(
        question,
        top_k=3
    )

    if not results:
        return "No documents have been indexed yet. Upload a PDF before asking a question."

    # 2. Extract text from retrieved chunks
    context_parts = []

    for result in results:
        text = result.payload["text"]
        context_parts.append(text)

    # 3. Combine chunks into context
    context = "\n\n".join(context_parts)

    # 4. Generate answer
    answer = generate_answer(
        question=question,
        context=context
    )

    return answer
