import hashlib
import json
from fastapi import HTTPException, status
from app.database import db_pool as db
from app.embedding_client import embedding_service
from app.parser import parser

class IngestService:
    async def ingest_document(
        self,
        file_name: str,
        content: str,
        metadata: dict,
    ) -> dict:
        """
        Parses a raw document, protects against duplicate injections via content hashing,
        generates vector embeddings from Gemini, and commits records atomically 
        using a transactional batch sequence.
        """
        if not db.pool:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database infrastructure offline."
            )

        # 1. Compute deterministic hash for idempotent deduplication
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        # 2. Extract parent text fields into structural chunk hierarchies
        partitions = parser.process_document(content)
        processed_parents = 0

        async with db.pool.acquire() as conn:
            async with conn.transaction():
                # 3. Check for structural identity collisions
                existing = await conn.fetchval(
                    """
                    SELECT id FROM parent_documents WHERE content_hash = $1
                    """,
                    content_hash
                )

                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Document already exists."
                    )

                for partition in partitions:
                    # 4. Seat the parent document tracking row
                    parent_id = await conn.fetchval(
                        """
                        INSERT INTO parent_documents (
                            file_name, content, content_hash, metadata
                        )
                        VALUES ($1, $2, $3, $4)
                        RETURNING id;
                        """,
                        file_name,
                        partition.parent_content,
                        content_hash,
                        json.dumps(metadata)  # Native string serialization for JSONB
                    )

                    # 5. Extract vector payloads for the pipeline
                    child_contents = [child.content for child in partition.children]
                    embeddings = await embedding_service.generate_embeddings(child_contents)

                    # 6. Map internal matrices to positional database arguments
                    # Fix: Wrap embedding in str() so asyncpg passes it as a string literal text representation for pgvector
                    records = [
                        (parent_id, child.chunk_index, child.content, str(embedding))
                        for child, embedding in zip(partition.children, embeddings)
                    ]

                    # 7. Execute rapid relational bulk insertion
                    await conn.executemany(
                        """
                        INSERT INTO document_chunks (
                            parent_id, chunk_index, content, embedding
                        )
                        VALUES ($1, $2, $3, $4);
                        """,
                        records
                    )

                    processed_parents += 1

        return {
            "status": "success",
            "processed_parents": processed_parents
        }

ingest_service = IngestService()