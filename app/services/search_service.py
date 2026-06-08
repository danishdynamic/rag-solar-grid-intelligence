from typing import Any, List
from app.database import db_pool
from app.config import settings
from google import genai
from google.genai import types


class SearchService:
    async def hybrid_search(
        self, query: str, limit: int = 3, metadata_filter: dict = None
    ) -> List[Any]:
        """
        Executes a Dense (Vector) + Sparse (Full-Text) Hybrid Search inside PostgreSQL.
        Calculates full-text search vectors on-the-fly to bypass missing DB columns.
        """
        # 1. Generate the dense embedding vector for the incoming search query
        client = genai.Client()

        embedding_response = client.models.embed_content(
            model=settings.EMBEDDING_MODEL,
            contents=query,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )

        # Defensive parsing layer
        embeddings = getattr(embedding_response, "embeddings", None)
        if not embeddings or embeddings[0] is None:
            raise RuntimeError("Failed to receive embedding from GenAI")

        first_embedding = embeddings[0]
        query_vector = getattr(first_embedding, "values", None)
        if query_vector is None and isinstance(first_embedding, dict):
            query_vector = first_embedding.get("values")

        if query_vector is None:
            raise RuntimeError("Failed to parse embedding values from GenAI response")

        # 2. Build the Hybrid SQL query with on-the-fly tsvector generation
        # 🎯 FIXED: Changed c.text_search_vector to to_tsvector('english', c.content)
        sql_query = """
            SELECT 
                c.id AS chunk_id, 
                c.parent_id,
                c.content AS chunk_content, 
                CAST((c.embedding <=> :vector) AS float) AS cosine_distance,
                p.metadata AS parent_metadata,
                CAST((1 - (c.embedding <=> :vector)) AS float) AS dense_score,
                CAST(ts_rank_cd(to_tsvector('english', c.content), plainto_tsquery('english', :query_text)) AS float) AS sparse_score
            FROM document_chunks c
            INNER JOIN parent_documents p ON c.parent_id = p.id
            ORDER BY (
                (1 - (c.embedding <=> :vector)) * 0.7 + 
                ts_rank_cd(to_tsvector('english', c.content), plainto_tsquery('english', :query_text)) * 0.3
            ) DESC
            LIMIT :limit;
        """

        # 🎯 FIXED: Keeps the pgvector string literal casting intact
        params = {
            "vector": str(query_vector), 
            "query_text": query, 
            "limit": limit
        }

        results = await db_pool.fetch_all(sql_query, params)
        return results


search_service = SearchService()