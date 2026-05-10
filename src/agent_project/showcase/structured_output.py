"""Agent with Structured Output — Agno docs example.

https://docs.agno.com/agents/usage/agent-with-structured-output

Returns a typed :class:`StockAnalysis` Pydantic instance instead of free-form
text. Small open-weight models can stumble on strict JSON output — if you see
parse errors when running with ``AGENT_PROVIDER=ollama``, try a stronger
tool/JSON model (``qwen2.5:14b``, ``llama3.1:8b``).
"""

from __future__ import annotations

from typing import List, Optional

from agno.agent import Agent
from pydantic import BaseModel, Field

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    build_model,
)


class StockAnalysis(BaseModel):
    """Schema the agent must populate."""

    ticker: str = Field(..., description="Stock ticker symbol")
    company_name: str = Field(..., description="Full company name")
    current_price: float = Field(..., description="Current price in USD")
    pe_ratio: Optional[float] = Field(None, description="P/E ratio")
    summary: str = Field(..., description="One-line summary")
    key_drivers: List[str] = Field(..., description="2-3 key growth drivers")
    key_risks: List[str] = Field(..., description="2-3 key risks")


def build_structured_output_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
) -> Agent:
    """Build an agent whose responses are validated against ``StockAnalysis``."""
    from agno.tools.yfinance import YFinanceTools

    return Agent(
        name="StructuredAnalyst",
        model=build_model(provider=provider, model_id=model_id),
        tools=[YFinanceTools()],
        output_schema=StockAnalysis,
    )


def demo() -> None:
    """Reproduce the docs’ NVIDIA structured-analysis run."""
    agent = build_structured_output_agent()
    response = agent.run("Analyze NVIDIA stock")
    analysis: StockAnalysis = response.content

    print(f"{analysis.company_name} ({analysis.ticker})")
    print(f"Price: ${analysis.current_price}")
    print(f"P/E Ratio: {analysis.pe_ratio if analysis.pe_ratio is not None else 'N/A'}")
    print(f"Summary: {analysis.summary}")
    print("Key Drivers:")
    for driver in analysis.key_drivers:
        print(f"  - {driver}")
    print("Key Risks:")
    for risk in analysis.key_risks:
        print(f"  - {risk}")


if __name__ == "__main__":
    demo()
