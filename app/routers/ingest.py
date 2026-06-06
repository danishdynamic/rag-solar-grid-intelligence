from fastapi import APIRouter, status
from app.schemas import DocumentIngestRequest
from app.services.ingest_service import ingest_service

router = APIRouter(tags=["Document Ingestion"])

@router.post("/ingest", status_code=status.HTTP_201_CREATED)
async def ingest_document(payload: DocumentIngestRequest):
    """Parses a target text document, vectors the segments, and commits them to the database."""
    return await ingest_service.ingest_document(
        file_name=payload.file_name,
        content=payload.content,
        metadata=payload.metadata,
    )