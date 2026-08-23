"""
Document ingestion endpoint: upload -> load -> clean -> chunk -> embed -> store.
"""
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException, status

from app.ingestion.chunker import chunk_text
from app.ingestion.loader import load_text_from_file, clean_text
from app.rag.vector_store import add_document_chunks, new_document_id
from app.schemas import IngestResponse

logger = logging.getLogger("documind.ingestion")
router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])

_ALLOWED_EXTENSIONS = (".pdf", ".txt", ".md")


@router.post("/upload", response_model=IngestResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(_ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {', '.join(_ALLOWED_EXTENSIONS)}",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

    try:
        raw_text = load_text_from_file(file.filename, file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    cleaned = clean_text(raw_text)
    if not cleaned:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="No extractable text found in file")

    chunks = chunk_text(cleaned)
    document_id = new_document_id()
    indexed_count = add_document_chunks(document_id, file.filename, chunks)

    logger.info("Ingested document=%s chunks=%d", file.filename, indexed_count)

    return IngestResponse(document_id=document_id, filename=file.filename, chunks_indexed=indexed_count)
