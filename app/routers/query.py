from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.schemas import QueryRequest
from app.services.query_service import query_service

router = APIRouter(tags=["RAG Query Engine"])

@router.post("/query/stream")
async def query_knowledge_base_stream(payload: QueryRequest):
    """
    Executes an end-to-end RAG operation using hybrid search and conversational memory, 
    streaming responses back token-by-token using an event generator.
    """
    # Create a unique session identifier if one wasn't passed by the client
    # For production, this could map to a user token or a unique frontend UUID
    session_id = payload.metadata_filter.get("session_id", "default_session_2026")

    # Return a chunked streaming response wrapped in text/event-stream headers
    return StreamingResponse(
        query_service.answer_question_stream(
            question=payload.question,
            session_id=session_id
        ),
        media_type="text/event-stream"
    )