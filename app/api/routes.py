from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydantic import BaseModel, Field

from app.generation.rag import ask_question
from app.retrieval.vector_store import (
    clear_documents,
    collection_has_documents,
    create_collection,
    list_documents,
)
from app.services.document_service import DocumentProcessingError, index_pdf

router = APIRouter(prefix="/api")


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2_000, description="Question about indexed documents")


class ChatResponse(BaseModel):
    success: bool
    question: str
    answer: str


class UploadResponse(BaseModel):
    success: bool
    message: str
    filename: str
    chunks_created: int


@router.post("/documents/upload", response_model=UploadResponse, tags=["Documents"], summary="Upload and index a PDF")
async def upload_document(file: UploadFile = File(..., description="PDF document to index")):
    filename = file.filename or "document.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files can be uploaded.")
    try:
        chunks_created = index_pdf(filename, await file.read())
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    finally:
        await file.close()
    return UploadResponse(success=True, message="Document uploaded and indexed successfully", filename=filename, chunks_created=chunks_created)


@router.post("/chat", response_model=ChatResponse, tags=["Chat"], summary="Ask about indexed documents")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question.")
    if not collection_has_documents():
        raise HTTPException(status_code=400, detail="No documents are indexed yet. Upload a PDF first.")
    try:
        answer = ask_question(question)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="The language model is unavailable. Ensure Ollama is running and try again.") from exc
    return ChatResponse(success=True, question=question, answer=answer)


@router.get("/documents", tags=["Documents"], summary="List indexed documents")
def get_documents():
    return {"success": True, "documents": list_documents()}


@router.delete("/documents", tags=["Documents"], summary="Clear indexed document vectors")
def delete_documents():
    try:
        clear_documents()
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Could not clear indexed documents.") from exc
    return {"success": True, "message": "Indexed documents cleared."}


@router.get("/health", tags=["System"], summary="Check application dependencies")
def health():
    try:
        create_collection()
        vector_database = True
    except Exception:
        vector_database = False
    return {"status": "healthy" if vector_database else "degraded", "rag": True, "vector_database": vector_database, "llm": True}
