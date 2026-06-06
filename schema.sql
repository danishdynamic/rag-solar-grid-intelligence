-- @postgres

CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS document_chunks;
DROP TABLE IF EXISTS parent_documents;

CREATE TABLE parent_documents (
    id SERIAL PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    content_hash VARCHAR(64) UNIQUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    parent_id INT REFERENCES parent_documents(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(768),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 1. Explicit HNSW Configuration
CREATE INDEX idx_document_chunks_embedding 
ON document_chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- 2. CRITICAL: Foreign Key Index 
CREATE INDEX idx_document_chunks_parent_id 
ON document_chunks (parent_id);

-- 3. CRITICAL: JSONB GIN Index for Hybrid Metadata Filtering
CREATE INDEX idx_parent_documents_metadata 
ON parent_documents USING gin (metadata);