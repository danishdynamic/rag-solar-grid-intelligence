from fastapi import APIRouter, status, BackgroundTasks 
from app.schemas import DocumentIngestRequest
from app.services.ingest_service import ingest_service

router = APIRouter(tags=["Document Ingestion"])


@router.post("/ingest", status_code=status.HTTP_202_ACCEPTED)
async def ingest_document(
    payload: DocumentIngestRequest, 
    background_tasks: BackgroundTasks  
):
    """
    Accepts a target text document and instantly queues it for asynchronous 
    parsing, embedding generation, and database storage.
    """
    # 4. Offload the heavy execution to the background worker pool
    background_tasks.add_task(
        ingest_service.ingest_document,
        file_name=payload.file_name,
        content=payload.content,
        metadata=payload.metadata,
    )

    # 5. Instantly return an acknowledgement payload to the client
    return {
        "status": "accepted",
        "message": f"Ingestion job for '{payload.file_name}' has been successfully queued for background processing."
    }