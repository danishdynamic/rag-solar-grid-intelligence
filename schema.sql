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
    embedding VECTOR(768) NOT NULL, -- Assuming 768 dimensions for Gemini embeddings
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 1. Create the conversational memory table
CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'user' or 'model'
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Index the session ID column so multi-turn lookups remain instant
CREATE INDEX IF NOT EXISTS idx_chat_history_session_id ON chat_history (session_id);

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

-- ==========================================
-- 1. HYBRID SEARCH UPGRADES (Sparse Search)
-- ==========================================

-- Add a tsvector column to the document_chunks table for text indexing
ALTER TABLE document_chunks ADD COLUMN IF NOT EXISTS text_search_vector tsvector;

-- Create a function to automatically convert chunk text to a search vector on insertion
CREATE OR REPLACE FUNCTION document_chunks_tsvector_trigger() RETURNS trigger AS $$
BEGIN
  new.text_search_vector := to_tsvector('english', new.content);
  RETURN new;
END
$$ LANGUAGE plpgsql;

-- Bind the trigger to the table so inserts/updates automatically handle the sparse indexing
CREATE OR REPLACE TRIGGER tsvectorupdate BEFORE INSERT OR UPDATE
ON document_chunks FOR EACH ROW EXECUTE FUNCTION document_chunks_tsvector_trigger();

-- 4. Backfill existing rows so they have a search vector generated
UPDATE document_chunks SET text_search_vector = to_tsvector('english', content);

-- Create a GIN index on the text search vector for lightning-fast keyword operations
CREATE INDEX IF NOT EXISTS idx_document_chunks_tsvector ON document_chunks USING gin(text_search_vector);


-- ==========================================
-- 2. CONVERSATIONAL MEMORY UPGRADES
-- ==========================================

CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'user' or 'model'
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index the session ID column so lookups for specific chat histories are instant
CREATE INDEX IF NOT EXISTS idx_chat_history_session_id ON chat_history (session_id);