"""Workbench — a more powerful Agno agent served via AgentOS.

Where the chat agent in :mod:`agent_project.agent` is a thin REPL persona,
the Workbench has filesystem access (the :class:`Workspace` tool, scoped to a
project directory), agentic memory, and short-term run history. It is wrapped
in an :class:`agno.os.AgentOS` so you get a FastAPI app, streaming, session
isolation, and an admin UI for free.

Run it via::

    python -m agent_project.main serve
    # or:
    agent-project serve
"""

from __future__ import annotations

import os
from pathlib import Path

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.os import AgentOS
from agno.tools.workspace import Workspace
from dotenv import load_dotenv

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    PROJECT_ROOT,
    _resolve_db_file,
    build_model,
)

load_dotenv()


DEFAULT_WORKBENCH_NAME = os.getenv("WORKBENCH_NAME", "Workbench")
DEFAULT_WORKBENCH_PROVIDER = os.getenv("WORKBENCH_PROVIDER", DEFAULT_PROVIDER)
DEFAULT_WORKBENCH_MODEL_ID = os.getenv("WORKBENCH_MODEL_ID", DEFAULT_MODEL_ID)
DEFAULT_WORKBENCH_DB_FILE = Path(
    os.getenv("WORKBENCH_DB_FILE", str(PROJECT_ROOT / "tmp" / "workbench.db"))
).expanduser()
DEFAULT_WORKSPACE_DIR = Path(
    os.getenv("WORKBENCH_WORKSPACE", str(PROJECT_ROOT))
).expanduser()


def build_workbench(
    *,
    name: str = DEFAULT_WORKBENCH_NAME,
    provider: str = DEFAULT_WORKBENCH_PROVIDER,
    model_id: str = DEFAULT_WORKBENCH_MODEL_ID,
    workspace_dir: str | Path = DEFAULT_WORKSPACE_DIR,
    num_history_runs: int = 3,
) -> Agent:
    """Build the Workbench :class:`Agent` (without serving it).

    Read/list/search are auto-allowed in ``workspace_dir``; write/edit/move/
    delete/shell require human confirmation, which AgentOS renders as approval
    prompts in the run timeline.

    The model backend follows :func:`agent_project.agent.build_model`. Override
    via the ``WORKBENCH_PROVIDER`` / ``WORKBENCH_MODEL_ID`` env vars (which
    fall back to ``AGENT_PROVIDER`` / ``AGENT_MODEL_ID``) or the explicit
    ``provider`` / ``model_id`` keyword arguments.
    """
    return Agent(
        name=name,
        model=build_model(provider=provider, model_id=model_id),
        tools=[
            Workspace(
                str(workspace_dir),
                allowed=["read", "list", "search"],
                confirm=["write", "edit", "move", "delete", "shell"],
            )
        ],
        enable_agentic_memory=True,
        add_history_to_context=True,
        num_history_runs=num_history_runs,
        debug_mode=True,
    )


def build_workbench_os(
    *,
    db_file: str | Path | None = None,
    tracing: bool = True,
    agent: Agent | None = None,
) -> AgentOS:
    """Build an :class:`AgentOS` wrapping the Workbench agent."""
    resolved_db = _resolve_db_file(db_file) if db_file is not None else _resolve_db_file(
        DEFAULT_WORKBENCH_DB_FILE
    )
    return AgentOS(
        agents=[agent or build_workbench()],
        tracing=tracing,
        db=SqliteDb(db_file=str(resolved_db)),
    )
