"""Main entry point for the arbitrage finder application."""

import asyncio

from src.agents.agent1 import ArbitrageAgentDependencies, arbitrage_agent_v1
from src.agents.utils.runners import run_interactive


async def main():
    """Run the arbitrage agent interactively."""
    # Example: Find arbitrage opportunities for a specific market
    # Replace with an actual market ID from your database
    deps = ArbitrageAgentDependencies(market_id="example-market-id")

    result = await run_interactive(
        agent=arbitrage_agent_v1,
        prompt="Find potential arbitrage opportunities related to this market.",
        deps=deps,
    )

    print("\n🎯 Arbitrage candidates found:", len(result))


if __name__ == "__main__":
    asyncio.run(main())
