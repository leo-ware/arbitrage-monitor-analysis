#!/usr/bin/env python3
"""Generate embeddings for markets using OpenRouter's embedding API via pydantic_ai.

This script:
1. Fetches markets closing on 12/31/2026
2. Concatenates title + description + rules_text
3. Generates embeddings using text-embedding-3-small via OpenRouter
4. Stores embeddings in the market_embeddings table

Usage:
    uv run python src/scripts/generate_embeddings.py

Environment Variables:
    OPENROUTER_API_KEY: Your OpenRouter API key
    POSTGRES_CONNECTION_STRING_READWRITE: Database connection with write access
"""

import asyncio
import os
import sys
from pathlib import Path

from pydantic_ai import Embedder
from pydantic_ai.embeddings import EmbeddingSettings
from tqdm import tqdm

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.database import execute_query, get_connection

# Configuration
MODEL_NAME = "openrouter:openai/text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536
BATCH_SIZE = 50  # Process in smaller batches for API rate limits


def get_markets_to_embed():
    """Fetch all markets closing on 12/31/2026 that don't have embeddings yet.

    Returns:
        polars.DataFrame: Markets with id, title, description, rules_text columns
    """
    # Note: Hardcoding model name since execute_query doesn't support params with connectorx
    query = f"""
    SELECT
        m.id,
        m.title,
        m.description,
        m.rules_text
    FROM market m
    LEFT JOIN market_embeddings me
        ON m.id = me.market_id
        AND me.model_name = '{MODEL_NAME}'
    WHERE EXTRACT(YEAR FROM m.close_time) = 2026
      AND EXTRACT(MONTH FROM m.close_time) = 12
      AND EXTRACT(DAY FROM m.close_time) = 31
      AND me.id IS NULL  -- Only markets without embeddings
    ORDER BY m.id
    """

    return execute_query(query, permissions="read")


def create_embedding_text(row):
    """Concatenate market fields into a single text for embedding.

    Args:
        row: polars row with title, description, rules_text

    Returns:
        str: Concatenated text
    """
    parts = []

    if row["title"]:
        parts.append(f"Title: {row['title']}")

    if row["description"]:
        parts.append(f"Description: {row['description']}")

    if row["rules_text"]:
        parts.append(f"Rules: {row['rules_text']}")

    return "\n".join(parts)


async def generate_embeddings_batch(embedder: Embedder, texts):
    """Generate embeddings for a batch of texts.

    Args:
        embedder: pydantic_ai Embedder instance
        texts: List of strings to embed

    Returns:
        list: List of embedding vectors
    """
    # Embed each text individually and collect results
    result = await embedder.embed_documents(texts)
    embeddings = [result.embeddings[i] for i in range(len(texts))]
    return embeddings


def insert_embeddings(market_ids, embeddings, embedding_texts):
    """Insert embeddings into the database.

    Args:
        market_ids: List of market UUIDs
        embeddings: List of embedding vectors
        embedding_texts: List of the texts that were embedded
    """
    # We need write permissions for this
    # Since we don't have a write-enabled connection string, we'll need to use
    # a different approach or grant permissions

    conn = get_connection(permissions="read_write")  # Will need to update this

    with conn.cursor() as cur:
        for market_id, embedding, text in zip(market_ids, embeddings, embedding_texts):
            cur.execute(
                """
                INSERT INTO market_embeddings (market_id, embedding, model_name, embedding_text)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (market_id, model_name) DO NOTHING
                """,
                (str(market_id), embedding, MODEL_NAME, text),
            )
        conn.commit()


async def main():
    """Main execution function."""
    # Check for OpenRouter API key
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found in environment variables")
        print("Please set it in your .env file or environment")
        sys.exit(1)

    # Initialize embedder with pydantic_ai
    embedder = Embedder(
        MODEL_NAME,
        settings=EmbeddingSettings(dimensions=EMBEDDING_DIMENSIONS),
    )

    # Fetch markets
    print("Fetching markets closing on 12/31/2026...")
    markets_df = get_markets_to_embed()
    total_markets = len(markets_df)

    if total_markets == 0:
        print("No markets to embed. All markets already have embeddings!")
        return

    print(f"Found {total_markets} markets to embed")

    # Estimate cost
    # OpenAI pricing: $0.02 per 1M tokens for text-embedding-3-small
    # Rough estimate: ~500 tokens average per market
    estimated_tokens = total_markets * 500
    estimated_cost = (estimated_tokens / 1_000_000) * 0.02
    print(f"Estimated cost: ${estimated_cost:.4f}")

    # Process in batches
    print(f"\nGenerating embeddings (batch size: {BATCH_SIZE})...")

    for i in tqdm(range(0, total_markets, BATCH_SIZE), desc="Processing batches"):
        batch_df = markets_df[i : i + BATCH_SIZE]

        # Create embedding texts
        embedding_texts = [
            create_embedding_text(row) for row in batch_df.iter_rows(named=True)
        ]

        # Generate embeddings
        embeddings = await generate_embeddings_batch(embedder, embedding_texts)

        # Insert into database
        market_ids = batch_df["id"].to_list()
        insert_embeddings(market_ids, embeddings, embedding_texts)

    print(f"\n✓ Successfully generated and stored {total_markets} embeddings!")
    print(f"Model: {MODEL_NAME}")
    print(f"Dimensions: {EMBEDDING_DIMENSIONS}")


if __name__ == "__main__":
    asyncio.run(main())
