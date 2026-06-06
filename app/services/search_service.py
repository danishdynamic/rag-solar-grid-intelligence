import json
from fastapi import HTTPException, status
from app.database import db
from app.embedding_client import embedding_service
from app.schemas import HybridSearchResult

class SearchService:
    async def semantic_search(
        self,
        query: str,
        limit: int,
        metadata_filter: dict,
    ) -> list[HybridSearchResult]:
        """
        Converts a natural language query into a vector representation via Gemini,
        executes an HNSW-indexed cosine distance search on pgvector, and filters
        results dynamically using JSONB containment operators.
        """
        if not db.pool:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database connection error."
            )

        # 1. Transform raw search query into standard 768-dimension vector
        query_embeddings = await embedding_service.generate_embeddings([query])
        query_vector = query_embeddings[0]

        # 2. Sequential SQL Architecture ($1: Vector, $2: Metadata Filter, $3: Limit)
        sql = """
        SELECT
            c.id AS chunk_id,
            c.parent_id,
            c.content AS chunk_content,
            (c.embedding <=> $1) AS cosine_dist,
            p.metadata AS parent_metadata
        FROM document_chunks c
        JOIN parent_documents p ON p.id = c.parent_id
        WHERE p.metadata @> $2::jsonb
        ORDER BY cosine_dist ASC
        LIMIT $3;
        """

        # 3. Open pipeline thread pool and execute search parameters
        async with db.pool.acquire() as conn:
            rows = await conn.fetch(
                sql,
                str(query_vector),  # 👈 Fix: Serialize list to string for pgvector parameter binding
                json.dumps(metadata_filter),  # Safe string serialization for JSONB matching
                limit
            )

        # 4. Map records directly into strict Pydantic schemas
        return [
            HybridSearchResult(
                chunk_id=row["chunk_id"],
                parent_id=row["parent_id"],
                chunk_content=row["chunk_content"],
                cosine_distance=row["cosine_dist"],
                parent_metadata=row["parent_metadata"] if isinstance(row["parent_metadata"], dict) 
                                else json.loads(row["parent_metadata"])
            )
            for row in rows
        ]

search_service = SearchService()