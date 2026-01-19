import asyncio
from functools import partial

import polars as pl
from pydantic_ai.tools import Tool

from src.utils.database import get_connection_string
from src.utils.formatters import df_to_agent_string


async def market_lookup(market_id: str) -> pl.DataFrame:
    """Looks up a market by its ID and returns all relevant information.

    Args:
        market_id: The UUID of the market to look up.

    Returns:
        A Polars DataFrame containing the market information.
    """
    sql_query = f"""
    SELECT
        id,
        title,
        description,
        rules_text,
        exchange,
        status,
        outcome_type,
        outcomes,
        tags,
        close_time,
        resolve_time,
        last_updated,
        external_id,
        event_id,
        url
    FROM market
    WHERE id = '{market_id}'
    """
    conn_string = get_connection_string("read")
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None, partial(pl.read_database_uri, sql_query, uri=conn_string)
    )
    return result


async def _market_lookup_tool(market_id: str) -> str:
    """Looks up a market by its ID and returns all relevant information.

    Args:
        market_id: The UUID of the market to look up.

    Returns:
        A string representation of the market information in markdown format.
    """
    df = await market_lookup(market_id)
    if df.is_empty():
        return f"No market found with ID: {market_id}"
    result = df_to_agent_string(df, format="markdown")
    return result


market_lookup_tool = Tool(_market_lookup_tool, takes_ctx=False)
