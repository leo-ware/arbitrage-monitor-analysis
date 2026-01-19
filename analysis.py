from pydantic_graph import End

from src.agents.agent1 import *


async def main():
    deps = ArbitrageAgentDependencies(market_id="3d78397c-6de9-4cc6-9a66-01586211838c")
    async with arbitrage_agent_v1.iter(deps=deps) as agent_run:
        node = agent_run.next_node

        all_nodes = [node]

        # Drive the iteration manually:
        while not isinstance(node, End):
            node = await agent_run.next(node)
            all_nodes.append(node)
            print(node)


result = await main()
# %%
import json
from typing import Any

from pydantic import BaseModel


def pydantic_list_to_json(models: list[BaseModel], indent: int = 2) -> str:
    """Convert a list of Pydantic models to pretty-printed JSON string."""
    return json.dumps(
        [model.model_dump() for model in models], indent=indent, default=str
    )


# &&
