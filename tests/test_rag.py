from app.generation.rag import ask_question


question = "What is this document about?"

answer = ask_question(question)

print("\nQUESTION:")
print(question)

print("\nANSWER:")
print(answer)