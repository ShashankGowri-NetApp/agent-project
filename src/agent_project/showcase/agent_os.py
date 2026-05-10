"""Federated AgentOS: hosts every showcase agent on one FastAPI app.

All six Agno-docs ‘Agents’ examples (see :mod:`agent_project.showcase`) are
registered as siblings on a single :class:`agno.os.AgentOS`. The admin UI
exposes them in a picker; sessions, runs, memories and tool histories stay
isolated per agent.

Bootstrap is shared:

- The OS keeps its own SQLite DB at ``tmp/showcase_os.db`` for orchestration.
- Per-agent state (storage history, user memories, the LanceDB recipes index)
  still lives in the per-agent files defined inside each showcase module.
- Provider selection follows ``AGENT_PROVIDER`` / ``AGENT_MODEL_ID``, the same
  as every other entry point in this project.

Run via the CLI::

    python -m agent_project.main serve --showcase
"""

from __future__ import annotations

from pathlib import Path

from agno.db.sqlite import SqliteDb
from agno.os import AgentOS

from agent_project.agent import PROJECT_ROOT, _resolve_db_file
from agent_project.showcase.followup_suggestions import build_followup_agent
from agent_project.showcase.knowledge import build_knowledge_agent
from agent_project.showcase.memory import build_memory_agent
from agent_project.showcase.storage import build_storage_agent
from agent_project.showcase.structured_output import build_structured_output_agent
from agent_project.showcase.tools import build_tools_agent


SHOWCASE_OS_DB_FILE = PROJECT_ROOT / "tmp" / "showcase_os.db"


def build_showcase_os(
    *,
    db_file: str | Path | None = None,
    tracing: bool = True,
    populate_knowledge: bool = True,
) -> AgentOS:
    """Construct an :class:`AgentOS` federating every showcase agent.

    Parameters
    ----------
    db_file:
        Override the orchestration SQLite path. Falls back to
        ``<repo>/tmp/showcase_os.db``. The parent directory is created
        automatically.
    tracing:
        Enable AgentOS run tracing (visible in the admin UI's run timeline).
    populate_knowledge:
        Whether the ``knowledge`` agent should ingest the Thai-recipes PDF on
        startup. Set to ``False`` for fast restarts once the LanceDB index
        already exists. Idempotent inserts are tolerated either way.
    """
    return AgentOS(
        agents=[
            build_tools_agent(),
            build_knowledge_agent(populate=populate_knowledge),
            build_memory_agent(),
            build_storage_agent(),
            build_structured_output_agent(),
            build_followup_agent(),
        ],
        tracing=tracing,
        db=SqliteDb(
            db_file=str(_resolve_db_file(db_file or SHOWCASE_OS_DB_FILE))
        ),
    )
