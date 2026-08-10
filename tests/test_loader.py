from app.ingestion.loader import load_pdf
from app.ingestion.chunker import create_chunks


pdf_path = "data/document.pdf"

text = load_pdf(pdf_path)

print("Total characters:", len(text))

chunks = create_chunks(text)

print("Number of chunks:", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print("\n")
    print(f"CHUNK {i + 1}")
    print(chunk[:500])