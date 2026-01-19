# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

An arbitrage finder for prediction markets that identifies mispriced opportunities across exchanges (Kalshi and Polymarket). The system uses AI agents with semantic search capabilities to find markets with potential arbitrage relationships:

1. **Same-event arbitrage**: Markets on different platforms for the same event where P(A) should equal P(B)
2. **Mutually exclusive events**: Markets where P(A) + P(B) <= 1
3. **Implication relationships**: Markets where outcome A implies outcome B, so P(A) <= P(B)

## Technology Stack

- **Python 3.13** with `uv` for dependency management
- **Database**: PostgreSQL with pgvector extension for semantic search
- **AI/ML**: pydantic-ai for agents and embeddings (via OpenRouter)
- **Data processing**: Polars DataFrames for all query results
- **Schema management**: Prisma for TypeScript/database introspection (client generated to `generated/prisma/`)

## Database Architecture

The database has three core tables:

- **market**: Stores prediction markets from exchanges with full-text search (`search_vector` tsvector) and metadata
- **market_embeddings**: Stores 1536-dimensional vector embeddings (OpenAI text-embedding-3-small) for semantic search
- **candidatepair**: Stores potential arbitrage pairs with LLM analysis and scoring

Markets are filtered to those closing on 12/31/2026 for current analysis.

## Environment Variables

Required in `.env`:
- `POSTGRES_CONNECTION_STRING_READONLY`: Read-only database access
- `POSTGRES_CONNECTION_STRING_READWRITE`: Write access for embedding generation
- `DATABASE_URL`: Admin access for schema changes
- `OPENROUTER_API_KEY`: For LLM and embedding API calls

## Common Commands

### Running Tests
```bash
uv run pytest                    # Run all tests
uv run pytest tests/test_database.py  # Run specific test file
```

### Database Operations
```bash
# Generate Prisma client (after schema changes)
npx prisma generate

# View database in Prisma Studio
npx prisma studio
```

### Scripts
```bash
# Generate embeddings for markets closing 12/31/2026
uv run python src/scripts/generate_embeddings.py

# Run database queries
uv run python src/scripts/run_query.py
```

### Development
```bash
# Run the main application
uv run python src/main.py

# Sync dependencies
uv sync
```

## Code Architecture

### Search System (Three Approaches)

The project implements three complementary search methods:

1. **ts_vector search** (`src/tools/ts_vector/tools.py`): PostgreSQL full-text search using tsvector, weighted by field (title=A, description=B, rules=C)
2. **Semantic search** (`src/tools/semantic_search/tools.py`): Vector similarity using pgvector with cosine distance operator `<=>`
3. **Whoosh search** (`src/tools/whoosh_search/`): Python-based text search (alternative implementation)

All search tools return Polars DataFrames converted to markdown strings via `df_to_agent_string()` for agent consumption.

### Agent System

- **Agent definition**: `src/agents/agent1.py` - Arbitrage-finding agent using pydantic-ai with static instructions about the three arbitrage relationship types
- **Tools**: Agents are equipped with search tools to find related markets
- Search tools are defined as pydantic_ai `Tool` objects with async implementations

### Database Layer

- **Connection management**: `src/utils/database.py` provides permission-scoped connection functions
  - `get_connection(permissions)`: Returns psycopg connection
  - `execute_query(query, params, permissions)`: Returns Polars DataFrame
  - `execute_non_query()`: For INSERT/UPDATE/DELETE operations
- **Permission types**: `"read"`, `"read_write"`, `"admin"` map to different connection strings
- All query results use Polars DataFrames, never pandas

### Embedding Generation

The `generate_embeddings.py` script:
- Fetches markets without embeddings
- Concatenates title + description + rules_text
- Uses pydantic_ai Embedder with OpenRouter
- Processes in batches of 50 for rate limiting
- Stores results in `market_embeddings` with ON CONFLICT handling

## Important Patterns

### SQL Query Construction
- Date filtering is done inline: `EXTRACT(YEAR FROM close_time) = 2026 AND EXTRACT(MONTH FROM close_time) = 12 AND EXTRACT(DAY FROM close_time) = 31`
- Vector search uses cosine distance: `me.embedding <=> '{embedding_str}'::vector`
- Full-text search uses: `search_vector @@ plainto_tsquery('english', '{query}')`

### Async Patterns
- Search tools are async but expose synchronous wrappers for pydantic_ai compatibility
- Use `asyncio.run()` for sync wrappers
- Database queries run in thread pools when called from async: `loop.run_in_executor()`

### Model Configuration
- Embedding model: `"openrouter:openai/text-embedding-3-small"` (1536 dimensions)
- Hardcoded in both embedding generation and search tools for consistency

### Data Flow
1. Markets fetched as Polars DataFrames
2. Transformed/filtered using Polars operations
3. Converted to markdown strings for LLM agent tools
4. Agents analyze and identify arbitrage candidates
