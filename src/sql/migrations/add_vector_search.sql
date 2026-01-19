-- Migration: Add market_embeddings table for vector similarity search
-- This enables semantic market matching using pgvector
-- Note: pgvector extension must be enabled first (CREATE EXTENSION vector;)

-- Step 1: Create market_embeddings table
CREATE TABLE market_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    market_id UUID NOT NULL REFERENCES market(id) ON DELETE CASCADE,
    embedding vector(1536),  -- OpenAI text-embedding-3-small dimensions
    model_name VARCHAR(255) NOT NULL,
    embedding_text TEXT,  -- The concatenated text that was embedded (for debugging)
    created_at TIMESTAMP DEFAULT NOW(),

    -- Prevent duplicate embeddings for same market+model combination
    UNIQUE(market_id, model_name)
);

-- Step 3: Create index on market_id for faster joins
CREATE INDEX market_embeddings_market_id_idx ON market_embeddings(market_id);

-- Step 4: Create HNSW index for fast vector similarity search
-- HNSW is optimal for <1M vectors, provides best query performance
-- Using cosine distance (most common for text embeddings)
CREATE INDEX market_embeddings_embedding_idx
ON market_embeddings
USING hnsw (embedding vector_cosine_ops);

-- Step 5: Analyze table to update statistics
ANALYZE market_embeddings;
