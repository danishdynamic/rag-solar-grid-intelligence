from pydantic import BaseModel, Field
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
    dense_score: float = Field(..., description="Cosine similarity vector alignment score [0 to 1].")
    sparse_score: float = Field(..., description="PostgreSQL full-text keyword ts_rank rating.")

class QueryRequest(BaseModel):
    question: str = Field(..., description="The natural language question for the RAG engine.")
    limit: int = Field(default=3, ge=1, le=20, description="The maximum number of matching text chunks to return.")
    metadata_filter: dict = Field(default_factory=dict, description="Optional structural filters for targeting specific documentation scopes.")

# 📑 New structured citation schema
class Citation(BaseModel):
    chunk_id: int
    chunk_content: str
    parent_metadata: dict

class QueryResponse(BaseModel):
    status: str
    answer: str
    citations: list[Citation] = []