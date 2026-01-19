import asyncio
from functools import partial

import polars as pl
from pydantic_ai.tools import Tool

from src.utils.database import get_connection_string
from src.utils.formatters import df_to_agent_string


async def ts_vector_search(query: str, limit: int = 10) -> pl.DataFrame:
    """Searches markets using ts_vector.

    Args:
        query: The search query.
        limit: The maximum number of results to return, default is 10.

    Returns:
        A Polars DataFrame containing the search results.
    """
    sql_query = f"""
    SELECT id, title, ts_rank(search_vector, plainto_tsquery('english', '{query}')) as score
        FROM market
        WHERE search_vector @@ plainto_tsquery('english', '{query}')
        AND EXTRACT(YEAR FROM close_time) = 2026
        AND EXTRACT(MONTH FROM close_time) = 12
        AND EXTRACT(DAY FROM close_time) = 31
        ORDER BY score DESC LIMIT {limit}
    """
    conn_string = get_connection_string("read")
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None, partial(pl.read_database_uri, sql_query, uri=conn_string)
    )
    return result


async def _ts_vector_search_tool(query: str, limit: int = 10) -> str:
    """Searches markets using ts_vector.

    Args:
        query: The search query.
        limit: The maximum number of results to return, default is 10.

    Returns:
        A string representation of the search results in markdown format.
    """
    df = await ts_vector_search(query, limit)
    result = df_to_agent_string(df, format="markdown")
    return result


ts_vector_search_tool = Tool(_ts_vector_search_tool, takes_ctx=False)
