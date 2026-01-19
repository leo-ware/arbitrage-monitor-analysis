-- Example vector similarity search queries for the market_embeddings table
-- These examples show how to perform semantic search using pgvector

-- Note: To use these queries, you first need to generate an embedding for your query text
-- using the same model (text-embedding-3-small). The Python tools in src/tools/vector_search/
-- handle this automatically.

-- Example 1: Find markets similar to a given embedding vector
-- Replace [0.1, 0.2, ...] with your actual 1536-dimensional embedding
SELECT
    m.id,
    m.title,
    m.description,
    m.exchange,
    m.close_time,
    1 - (me.embedding <=> '[0.1,0.2,0.3,...]'::vector) as similarity_score
FROM market_embeddings me
JOIN market m ON me.market_id = m.id
WHERE me.model_name = 'openrouter:openai/text-embedding-3-small'
ORDER BY me.embedding <=> '[0.1,0.2,0.3,...]'::vector
LIMIT 10;

-- Example 2: Find similar markets with additional filters
SELECT
    m.id,
    m.title,
    m.exchange,
    m.status,
    m.close_time,
    1 - (me.embedding <=> '[0.1,0.2,0.3,...]'::vector) as similarity_score
FROM market_embeddings me
JOIN market m ON me.market_id = m.id
WHERE me.model_name = 'openrouter:openai/text-embedding-3-small'
  AND m.status = 'OPEN'  -- Only open markets
  AND m.close_time > NOW()  -- Only future markets
  AND EXTRACT(YEAR FROM m.close_time) = 2026
  AND EXTRACT(MONTH FROM m.close_time) = 12
  AND EXTRACT(DAY FROM m.close_time) = 31
ORDER BY me.embedding <=> '[0.1,0.2,0.3,...]'::vector
LIMIT 20;

-- Example 3: Find similar markets from a specific exchange
SELECT
    m.id,
    m.title,
    m.exchange,
    1 - (me.embedding <=> '[0.1,0.2,0.3,...]'::vector) as similarity_score
FROM market_embeddings me
JOIN market m ON me.market_id = m.id
WHERE me.model_name = 'openrouter:openai/text-embedding-3-small'
  AND m.exchange = 'POLYMARKET'
ORDER BY me.embedding <=> '[0.1,0.2,0.3,...]'::vector
LIMIT 10;

-- Example 4: Compare two markets' embeddings
-- Find markets similar to a specific market
SELECT
    m2.id,
    m2.title,
    m2.exchange,
    1 - (me1.embedding <=> me2.embedding) as similarity_score
FROM market_embeddings me1
CROSS JOIN market_embeddings me2
JOIN market m2 ON me2.market_id = m2.id
WHERE me1.market_id = 'YOUR-MARKET-UUID-HERE'
  AND me1.model_name = 'openrouter:openai/text-embedding-3-small'
  AND me2.model_name = 'openrouter:openai/text-embedding-3-small'
  AND me1.market_id != me2.market_id  -- Exclude the same market
ORDER BY me1.embedding <=> me2.embedding
LIMIT 10;

-- Example 5: Get embedding statistics
SELECT
    COUNT(*) as total_embeddings,
    COUNT(DISTINCT market_id) as unique_markets,
    model_name,
    MIN(created_at) as first_created,
    MAX(created_at) as last_created
FROM market_embeddings
GROUP BY model_name;

-- Distance Operators in pgvector:
-- <=> : Cosine distance (most common for text embeddings, range 0-2, lower is more similar)
-- <-> : L2/Euclidean distance
-- <#> : Inner product distance

-- Similarity vs Distance:
-- Cosine similarity = 1 - cosine_distance
-- So: similarity_score = 1 - (embedding <=> query_vector)
-- Similarity score ranges from -1 to 1, where 1 is identical and 0 is unrelated

-- Performance Note:
-- The HNSW index on the embedding column makes these queries very fast.
-- For 3,417 embeddings, searches typically complete in under 10ms.
