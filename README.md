# AI Document Intelligence

AI Document Intelligence is a local web application for asking questions about PDF documents. It uses retrieval-augmented generation (RAG): before the language model answers, the application finds the most relevant passages from the PDFs you uploaded and supplies them as context.

The project is intentionally small and local. Documents, vectors, embeddings, and answers stay on the machine running the application, apart from any model downloads required during initial setup.

## What it does

- Upload and index text-based PDF files
- Extract PDF text with PyMuPDF
- Split text into overlapping chunks
- Create semantic embeddings with `all-MiniLM-L6-v2`
- Store embeddings in a local Qdrant database
- Retrieve the most relevant chunks for each question
- Generate a grounded answer with the local Ollama model `llama3.2:3b`
- View and clear the indexed document list from the browser

## Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) installed and running
- The Ollama model used by this project:

```bash
ollama pull llama3.2:3b
```

The first embedding request may download the Sentence Transformers model if it is not already cached locally.

## Quick start

From the project root:

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The API documentation is also available at:

- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) — Swagger UI
- [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc) — ReDoc

## Using the application

1. Open the web app in the browser.
2. In **Add sources**, choose a `.pdf` file and select **Add to workspace**.
3. Wait for the indexing confirmation. The document appears under **Your sources**.
4. Ask a question in the chat input, for example: `What are the key takeaways?`
5. The app retrieves related passages and asks Ollama to answer using that context only.

**Clear documents** deletes vectors from Qdrant but does not delete the original PDF files saved in `data/`.

## RAG flow

### Indexing a PDF

```text
Browser upload
    |
    v
POST /api/documents/upload
    |
    v
Save PDF in data/
    |
    v
PyMuPDF extracts text
    |
    v
Chunk text (1,000 characters, 200-character overlap)
    |
    v
Sentence Transformer creates a 384-dimension vector per chunk
    |
    v
Qdrant stores vector + chunk text + filename
```

### Answering a question

```text
Browser chat question
    |
    v
POST /api/chat
    |
    v
Embed the question with the same Sentence Transformer model
    |
    v
Qdrant semantic search (top 3 similar chunks)
    |
    v
Combine matching chunk text into context
    |
    v
Ollama llama3.2:3b receives context + question
    |
    v
Grounded answer returned to the chat UI
```

The prompt instructs Ollama to use only the retrieved context and to say when the answer is not present in the document.

## Architecture

The application is a single FastAPI service that serves both the API and the frontend. There is no separate frontend build step and no external database service.

```text
                     ┌─────────────────────────────┐
                     │ Browser                      │
                     │ HTML + CSS + Vanilla JS       │
                     └──────────────┬──────────────┘
                                    │ HTTP
                     ┌──────────────▼──────────────┐
                     │ FastAPI                       │
                     │ app/main.py + api/routes.py   │
                     └───────┬──────────────┬───────┘
                             │              │
                 upload/indexing        question/answer
                             │              │
                     ┌───────▼──────┐ ┌────▼──────────────┐
                     │ Document      │ │ RAG orchestration │
                     │ service       │ │ retriever + LLM   │
                     └───────┬──────┘ └────┬──────────────┘
                             │              │
              ┌──────────────▼───┐      ┌──▼────────────────┐
              │ Ingestion         │      │ Qdrant local       │
              │ loader/chunker/   │◄────►│ semantic vectors   │
              │ embedder          │      └───────────────────┘
              └───────────────────┘               │
                                                   ▼
                                          ┌───────────────────┐
                                          │ Ollama local LLM  │
                                          └───────────────────┘
```

## Project structure

```text
ai_document_intelligence/
├── app/
│   ├── main.py                 # FastAPI app, static files, root page
│   ├── config.py               # Project/data/Qdrant/frontend paths
│   ├── api/routes.py           # HTTP endpoints and Pydantic models
│   ├── services/
│   │   └── document_service.py # Coordinates saving and indexing an upload
│   ├── ingestion/
│   │   ├── loader.py           # PDF text extraction (PyMuPDF)
│   │   ├── chunker.py          # Overlapping character chunking
│   │   └── embedder.py         # Lazy Sentence Transformer embedding model
│   ├── retrieval/
│   │   ├── vector_store.py     # Local Qdrant collection and document helpers
│   │   └── retriever.py        # Vector similarity search
│   ├── generation/
│   │   ├── rag.py              # Retrieval + context construction workflow
│   │   └── llm.py              # Ollama prompt and answer generation
│   └── frontend/
│       ├── index.html          # Product UI structure
│       ├── style.css           # Responsive visual design
│       └── app.js              # Upload, chat, and document-list behavior
├── data/                       # Uploaded PDFs (kept when vectors are cleared)
├── qdrant_data/                # Local Qdrant storage; generated at runtime
├── tests/                      # Small pipeline exploration scripts
├── pyproject.toml              # Python dependencies and project metadata
└── .env                        # Local environment variables (not committed)
```

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Serves the web application |
| `POST` | `/api/documents/upload` | Uploads and indexes a PDF (`multipart/form-data`, field name: `file`) |
| `GET` | `/api/documents` | Lists unique indexed document filenames |
| `DELETE` | `/api/documents` | Deletes indexed vectors and recreates the empty collection |
| `POST` | `/api/chat` | Answers a question using indexed documents |
| `GET` | `/api/health` | Reports basic application and vector-store health |

Example chat request:

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is this document about?"}'
```

Example response:

```json
{
  "success": true,
  "question": "What is this document about?",
  "answer": "..."
}
```

## Data and privacy

- Qdrant runs in embedded local mode and stores its files in `qdrant_data/`.
- PDFs are saved in `data/` using a generated prefix to avoid overwriting a file with the same name.
- Indexed chunks store `text` and `filename` payload fields with their vectors.
- Ollama is called through its local API; no OpenAI API key is required by the current implementation.
- Do not commit `.env`, `qdrant_data/`, or uploaded documents containing sensitive information.

## Error handling

The API returns clean JSON errors for invalid file types, empty or unreadable PDFs, PDFs with no extractable text, embedding/storage errors, empty questions, no indexed documents, and an unavailable Ollama service. Internal Python traces are not returned to the browser.

## Troubleshooting

### Ollama answer requests fail

Make sure Ollama is running and the required model is present:

```bash
ollama list
ollama pull llama3.2:3b
```

### A PDF cannot be processed

The application supports PDFs with extractable text. Image-only scanned PDFs need OCR before they can be indexed. Confirm the selected file has a `.pdf` extension and is not empty or password protected.

### Qdrant reports that its storage is already in use

Local Qdrant permits one process to access `qdrant_data/` at a time. Stop other running app instances, then start the server again. Do not run multiple Uvicorn workers with this embedded local setup.

### Start fresh

Use **Clear documents** in the UI or call `DELETE /api/documents`. This removes the search index only. If you also want to remove uploaded PDFs, delete the specific files you no longer need from `data/` manually.

## Development notes

The existing RAG implementation is deliberately kept simple: dense semantic retrieval, top-three context chunks, and one local LLM generation call. It does not use reranking, hybrid search, agents, cloud services, user authentication, or a relational database.
