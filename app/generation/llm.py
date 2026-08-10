from ollama import chat


def generate_answer(
    question: str,
    context: str
) -> str:

    prompt = f"""
You are an AI document assistant.

Answer the user's question using ONLY
the information provided in the context.

If the answer cannot be found in the context,
say:

"I couldn't find the answer in the document."

Do not make up information.

Context:
{context}

Question:
{question}
"""

    response = chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]