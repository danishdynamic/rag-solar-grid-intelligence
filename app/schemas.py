from pydantic import BaseModel
from typing import Dict, Any

class DocumentIngestRequest(BaseModel):
    file_name: str
    content: str
    metadata: Dict[str, Any] = {}

class SearchQueryRequest(BaseModel):
    query: str
    limit: int = 3
    metadata_filter: Dict[str, Any] = {}

class HybridSearchResult(BaseModel):
    chunk_id: int
    parent_id: int
    chunk_content: str
    cosine_distance: float
    parent_metadata: Dict[str, Any]