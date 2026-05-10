"""Agent with Storage — Agno docs example.

https://docs.agno.com/agents/usage/agent-with-storage

Conversation persistence across runs via ``session_id`` plus
``add_history_to_context``. Re-running the script with the same ``session_id``
picks up where the previous run left off.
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


STORAGE_DB_FILE = str(PROJECT_ROOT / "tmp" / "showcase_storage.db")
DEFAULT_SESSION_ID = "showcase-finance-session"


def build_storage_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
    num_history_runs: int = 5,
) -> Agent:
    """Build the conversation-persistent finance analyst."""
    from agno.tools.yfinance import YFinanceTools

    return Agent(
        name="FinanceAnalyst",
        model=build_model(provider=provider, model_id=model_id),
        tools=[YFinanceTools()],
        db=SqliteDb(db_file=STORAGE_DB_FILE),
        add_history_to_context=True,
        num_history_runs=num_history_runs,
        markdown=True,
    )


def demo(session_id: str = DEFAULT_SESSION_ID) -> None:
    """Reproduce the docs’ NVIDIA → AMD → comparison three-turn scenario."""
    agent = build_storage_agent()

    agent.print_response(
        "Give me a quick analysis of NVIDIA",
        session_id=session_id,
        stream=True,
    )
    agent.print_response(
        "Compare that to AMD",
        session_id=session_id,
        stream=True,
    )
    agent.print_response(
        "Which looks like the better investment?",
        session_id=session_id,
        stream=True,
    )


if __name__ == "__main__":
    demo()
