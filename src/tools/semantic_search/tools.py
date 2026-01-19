"""Vector search tools for semantic market similarity using pgvector embeddings."""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from pydantic_ai import Embedder
from pydantic_ai.embeddings import EmbeddingSettings
from pydantic_ai.tools import Tool

from utils.database import execute_query
from utils.formatters import df_to_agent_string

# Configuration
MODEL_NAME = "openrouter:openai/text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536


async def vector_search(query: str, limit: int = 10):
    """Search for semantically similar markets using vector embeddings.

    Args:
        query: The search query text
        limit: Maximum number of results to return (default: 10)

    Returns:
        polars.DataFrame: Markets with id, title, similarity_score columns
    """
    # Generate embedding for the query
    embedder = Embedder(
        MODEL_NAME,
        settings=EmbeddingSettings(dimensions=EMBEDDING_DIMENSIONS),
    )

    # Embed the query text as a document
    result = await embedder.embed([query], input_type="document")
    query_embedding = result.embeddings[0]

    # Convert embedding to PostgreSQL vector format
    embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"

    # Perform vector similarity search
    sql_query = f"""
    SELECT
        m.id,
        m.title,
        m.description,
        m.exchange,
        m.close_time,
        m.status,
        m.url,
        1 - (me.embedding <=> '{embedding_str}'::vector) as similarity_score
    FROM market_embeddings me
    JOIN market m ON me.market_id = m.id
    WHERE me.model_name = '{MODEL_NAME}'
      AND EXTRACT(YEAR FROM m.close_time) = 2026
      AND EXTRACT(MONTH FROM m.close_time) = 12
      AND EXTRACT(DAY FROM m.close_time) = 31
    ORDER BY me.embedding <=> '{embedding_str}'::vector
    LIMIT {limit}
    """

    return execute_query(sql_query, permissions="read")


def vector_search_sync(query: str, limit: int = 10):
    """Synchronous wrapper for vector_search.

    Args:
        query: The search query text
        limit: Maximum number of results to return (default: 10)

    Returns:
        polars.DataFrame: Markets with id, title, similarity_score columns
    """
    return asyncio.run(vector_search(query, limit))


async def _vector_search_tool(query: str, limit: int = 10) -> str:
    """Search for semantically similar markets using vector embeddings.

    This tool finds markets that are semantically similar to the query text,
    even if they don't contain the exact keywords. It uses AI embeddings to
    understand the meaning and context of the query.

    Args:
        query: The search query describing what you're looking for
        limit: Maximum number of results to return (default: 10)

    Returns:
        str: Markdown-formatted table of similar markets with scores
    """
    df = await vector_search(query, limit)
    result = df_to_agent_string(df, format="markdown")
    return result


# Export as pydantic_ai Tool
semantic_search_tool = Tool(_vector_search_tool, takes_ctx=False)
