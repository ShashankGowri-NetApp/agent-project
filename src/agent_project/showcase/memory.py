"""Agent with Memory — Agno docs example.

https://docs.agno.com/agents/usage/agent-with-memory

User-level memory that survives across sessions. Both the chat model and the
:class:`MemoryManager` model follow this project's provider switch.
"""

from __future__ import annotations

from agno.agent import Agent
from agno.db.sqlite import SqliteDb

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    PROJECT_ROOT,
    build_model,
)


MEMORY_DB_FILE = str(PROJECT_ROOT / "tmp" / "showcase_memory.db")
DEFAULT_USER_ID = "investor@example.com"


def build_memory_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
) -> Agent:
    """Build the memory-enabled investor agent."""
    from agno.memory import MemoryManager
    from agno.tools.yfinance import YFinanceTools

    db = SqliteDb(db_file=MEMORY_DB_FILE)
    memory_manager = MemoryManager(
        model=build_model(provider=provider, model_id=model_id),
        db=db,
    )

    return Agent(
        name="MemoryInvestor",
        model=build_model(provider=provider, model_id=model_id),
        tools=[YFinanceTools()],
        db=db,
        memory_manager=memory_manager,
        enable_agentic_memory=True,
        markdown=True,
    )


def demo(user_id: str = DEFAULT_USER_ID) -> None:
    """Reproduce the docs’ two-turn preferences scenario."""
    from rich.pretty import pprint

    agent = build_memory_agent()

    agent.print_response(
        "I'm interested in AI and semiconductor stocks. "
        "My risk tolerance is moderate.",
        user_id=user_id,
        stream=True,
    )
    agent.print_response(
        "What stocks would you recommend for me?",
        user_id=user_id,
        stream=True,
    )

    memories = agent.get_user_memories(user_id=user_id)
    print("\nStored Memories:")
    pprint(memories)


if __name__ == "__main__":
    demo()
