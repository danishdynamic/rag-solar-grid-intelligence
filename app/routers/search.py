from fastapi import APIRouter, status, HTTPException
from app.schemas import SearchQueryRequest, HybridSearchResult
from app.services.search_service import search_service

router = APIRouter(tags=["Hybrid Search Engine"])

@router.post("/search", response_model=list[HybridSearchResult], status_code=status.HTTP_200_OK)
async def search_documents(payload: SearchQueryRequest):
    """
    Executes a combined semantic vector search (HNSW) and literal keyword search 
    (tsvector GIN) across asset document boundaries using reciprocal score weighting.
    """
    try:
        # Call the updated hybrid service method
        results = await search_service.hybrid_search(
            query=payload.query,
            limit=payload.limit,
            metadata_filter=payload.metadata_filter,
        )
        
        # asyncpg rows automatically parse into Pydantic models when keys align
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Hybrid search pipeline execution dropped: {str(e)}"
        )