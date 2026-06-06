from fastapi import APIRouter, status
from app.schemas import SearchQueryRequest, HybridSearchResult
from app.services.search_service import search_service

router = APIRouter(tags=["Semantic Search"])

@router.post("/search", response_model=list[HybridSearchResult], status_code=status.HTTP_200_OK)
async def search_documents(payload: SearchQueryRequest):
    """Executes an HNSW-indexed vector search across document boundaries."""
    return await search_service.semantic_search(
        query=payload.query,
        limit=payload.limit,
        metadata_filter=payload.metadata_filter,
    )