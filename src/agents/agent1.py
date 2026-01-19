from typing import Any, Literal, TypeVar

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext
from pydantic_ai.usage import UsageLimits

from src.tools.market_lookup import market_lookup_tool
from src.tools.semantic_search import semantic_search_tool
from src.tools.ts_vector import ts_vector_search_tool


class ArbitrageAgentDependencies(BaseModel):
    market_id: str


class ArbitrageCandidate(BaseModel):
    market_id: str
    description: str
    confidence: Literal["high", "medium", "low"]


class ArbitrageResult(BaseModel):
    thinking: str
    candidates: list[ArbitrageCandidate]


static_instructions = f"""
Your job is to find prediction markets that are possible arbitrage opportunities.

These will come in one of two main forms:
    1. Markets where prices should be the same: There could be two markets
    on the same event. These might be on different platforms. Since, A = B, P(A) = P(B).
    2. Markets on mutually exclusive events: These are markets where one of the events
    on the first market precludes an event on the second market. So, ~(A & B), implying that
    P(A) + P(B) <= 1.
    3. Markets where one result implies another: These would be pairs of markets where
    an outcome from one market (call this event A) implies an outcome from another market
    (call this event B). Since, A -> B, P(B) <= P(A).

Be careful when inspecting the exact resolution criteria. It can sometimes be the case that,
due to details of the resolution criteria, one of these relationships is not exact. If you
aren't sure, make sure to note it down.

You will be equipped with search tools to help you find relevant markets. You should use these
tools to find markets that meet the criteria for arbitrage opportunities.

Return your response as a JSON object with the following schema.
{ArbitrageResult.model_fields}
{ArbitrageCandidate.model_fields}
"""

arbitrage_agent_v1 = Agent(
    model="openrouter:openai/gpt-oss-120b",
    name="arbitrage-agent-v1",
    deps_type=ArbitrageAgentDependencies,
    output_type=ArbitrageResult,
    tools=[
        ts_vector_search_tool,
        market_lookup_tool,
        semantic_search_tool,
    ],
    instructions=static_instructions,
)


@arbitrage_agent_v1.instructions
def specify_market_id(ctx: RunContext):
    return f"You are searching for arbitrages on the following market: {{market_id: '{ctx.deps.market_id}'}}"
