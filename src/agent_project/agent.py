"""Agent factory.

Centralizes how an :class:`agno.agent.Agent` is constructed so the rest of the
codebase (CLI, examples, future API server) stays thin and consistent.

Provider selection is controlled by the ``AGENT_PROVIDER`` env var (or the
``provider`` keyword on :func:`build_agent`):

- ``openai`` (default) — cloud OpenAI via ``OpenAIChat``. Needs ``OPENAI_API_KEY``.
- ``ollama`` — local models via the Ollama daemon. Needs ``ollama`` running and
  the model pulled (e.g. ``ollama pull qwen2.5:7b``).
- ``lmstudio`` — local LM Studio via its OpenAI-compatible server.
- ``openai_like`` — any other OpenAI-compatible HTTP endpoint (vLLM, llama.cpp
  ``llama-server``, OpenRouter, LiteLLM proxy, ...). Requires
  ``OPENAI_LIKE_BASE_URL``.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from dotenv import load_dotenv

load_dotenv()


DEFAULT_PROVIDER = os.getenv("AGENT_PROVIDER", "openai").lower()
DEFAULT_MODEL_ID = os.getenv("AGENT_MODEL_ID", "gpt-4o-mini")
DEFAULT_AGENT_NAME = os.getenv("AGENT_NAME", "AgentProject")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Anchor the default DB to the repo root so it's stable regardless of cwd.
# Layout: <repo>/src/agent_project/agent.py -> parents[2] is the repo root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_FILE = Path(
    os.getenv("AGENT_DB_FILE", str(PROJECT_ROOT / "tmp" / "agno.db"))
).expanduser()

DEFAULT_INSTRUCTIONS: tuple[str, ...] = (
    "You are a helpful, concise assistant.",
    "Prefer bullet points and short paragraphs over walls of text.",
    "When you are uncertain, say so explicitly instead of guessing.",
)


def _resolve_db_file(db_file: str | Path | None) -> Path:
    """Expand the requested SQLite path and ensure its parent directory exists."""
    path = Path(db_file).expanduser() if db_file else DEFAULT_DB_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def build_model(
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
) -> Any:
    """Construct the Agno model object for the requested provider.

    Provider-specific imports are lazy so that, for example, the ``ollama``
    Python package is only required when ``provider="ollama"`` is actually
    selected.
    """
    provider = provider.lower()

    if provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add "
                "your key, or switch to a local provider with "
                "AGENT_PROVIDER=ollama."
            )
        from agno.models.openai import OpenAIChat

        return OpenAIChat(id=model_id)

    if provider == "ollama":
        from agno.models.ollama import Ollama

        return Ollama(id=model_id, host=OLLAMA_HOST)

    if provider == "lmstudio":
        from agno.models.lmstudio import LMStudio

        return LMStudio(id=model_id)

    if provider == "openai_like":
        base_url = os.getenv("OPENAI_LIKE_BASE_URL")
        if not base_url:
            raise RuntimeError(
                "AGENT_PROVIDER=openai_like requires OPENAI_LIKE_BASE_URL "
                "(e.g. http://localhost:8000/v1)."
            )
        from agno.models.openai.like import OpenAILike

        return OpenAILike(
            id=model_id,
            api_key=os.getenv("OPENAI_LIKE_API_KEY", "not-needed"),
            base_url=base_url,
        )

    raise ValueError(
        f"Unknown AGENT_PROVIDER={provider!r}. "
        "Use one of: openai, ollama, lmstudio, openai_like."
    )


def build_agent(
    *,
    name: str = DEFAULT_AGENT_NAME,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
    instructions: Iterable[str] = DEFAULT_INSTRUCTIONS,
    tools: list[Any] | None = None,
    markdown: bool = True,
    db_file: str | Path | None = None,
) -> Agent:
    """Build a configured Agno ``Agent``.

    Parameters
    ----------
    name:
        Display name shown in logs and traces.
    provider:
        Model backend. One of ``openai``, ``ollama``, ``lmstudio``,
        ``openai_like``. Defaults to ``AGENT_PROVIDER`` env var or ``openai``.
    model_id:
        Provider-specific model id. Defaults to ``AGENT_MODEL_ID`` env var.
        For OpenAI use e.g. ``gpt-4o-mini``; for Ollama use a pulled tag like
        ``qwen2.5:7b`` or ``llama3.1:8b``.
    instructions:
        System-level guidance for the agent.
    tools:
        Optional list of Agno tool instances. Pass ``None`` for a chat-only agent.
    markdown:
        Whether the agent should format output as markdown.
    db_file:
        Override the SQLite session-store location. Falls back to ``AGENT_DB_FILE``
        and finally to ``<repo>/tmp/agno.db``. The parent directory is created
        automatically.
    """
    return Agent(
        name=name,
        model=build_model(provider=provider, model_id=model_id),
        db=SqliteDb(db_file=str(_resolve_db_file(db_file))),
        instructions=list(instructions),
        tools=tools or [],
        markdown=markdown,
    )
