-- Example full-text search queries for the market table
-- The search_vector column contains weighted tsvector data from title (A), description (B), and rules_text (C)

-- Basic search: Find markets mentioning "bitcoin"
SELECT
    id,
    title,
    exchange,
    close_time,
    ts_rank(search_vector, to_tsquery('english', 'bitcoin')) as rank
FROM market
WHERE search_vector @@ to_tsquery('english', 'bitcoin')
ORDER BY rank DESC
LIMIT 10;

-- Multiple terms with AND: Find markets about "bitcoin" AND "price"
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, to_tsquery('english', 'bitcoin & price')) as rank
FROM market
WHERE search_vector @@ to_tsquery('english', 'bitcoin & price')
ORDER BY rank DESC
LIMIT 10;

-- Multiple terms with OR: Find markets about "bitcoin" OR "ethereum"
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, to_tsquery('english', 'bitcoin | ethereum')) as rank
FROM market
WHERE search_vector @@ to_tsquery('english', 'bitcoin | ethereum')
ORDER BY rank DESC
LIMIT 10;

-- Phrase search: Find markets with words near each other
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, phraseto_tsquery('english', 'federal reserve')) as rank
FROM market
WHERE search_vector @@ phraseto_tsquery('english', 'federal reserve')
ORDER BY rank DESC
LIMIT 10;

-- Negation: Find markets about "trump" but NOT "election"
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, to_tsquery('english', 'trump & !election')) as rank
FROM market
WHERE search_vector @@ to_tsquery('english', 'trump & !election')
ORDER BY rank DESC
LIMIT 10;

-- Prefix search: Find markets with words starting with "crypto"
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, to_tsquery('english', 'crypto:*')) as rank
FROM market
WHERE search_vector @@ to_tsquery('english', 'crypto:*')
ORDER BY rank DESC
LIMIT 10;

-- Simple text search (plainto_tsquery - handles plain text)
-- Good for user input without requiring query syntax
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, plainto_tsquery('english', 'stock market crash')) as rank
FROM market
WHERE search_vector @@ plainto_tsquery('english', 'stock market crash')
ORDER BY rank DESC
LIMIT 10;

-- Web search style (websearch_to_tsquery - handles quotes and OR)
-- Example: "artificial intelligence" OR ai
SELECT
    id,
    title,
    exchange,
    ts_rank(search_vector, websearch_to_tsquery('english', '"artificial intelligence" OR ai')) as rank
FROM market
WHERE search_vector @@ websearch_to_tsquery('english', '"artificial intelligence" OR ai')
ORDER BY rank DESC
LIMIT 10;

-- Count results for a search
SELECT COUNT(*) as matching_markets
FROM market
WHERE search_vector @@ plainto_tsquery('english', 'presidential election');

-- Search with additional filters
SELECT
    id,
    title,
    exchange,
    close_time,
    status,
    ts_rank(search_vector, plainto_tsquery('english', 'sports')) as rank
FROM market
WHERE search_vector @@ plainto_tsquery('english', 'sports')
  AND status = 'OPEN'
  AND close_time > NOW()
ORDER BY rank DESC
LIMIT 20;
