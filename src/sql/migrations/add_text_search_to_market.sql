-- Migration: Add full-text search to market table
-- This adds a tsvector column with weighted concatenation of title, description, and rules_text
-- and creates a GIN index for fast text search queries

-- Step 1: Add generated column for full-text search
-- Weights: A (highest) for title, B for description, C for rules_text
ALTER TABLE market
ADD COLUMN search_vector tsvector
GENERATED ALWAYS AS (
  setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
  setweight(to_tsvector('english', coalesce(description, '')), 'B') ||
  setweight(to_tsvector('english', coalesce(rules_text, '')), 'C')
) STORED;

-- Step 2: Create GIN index for fast searches
CREATE INDEX market_search_vector_idx ON market USING GIN(search_vector);

-- Step 3: Analyze the table to update statistics
ANALYZE market;
