"""Agent factory.

Centralizes how an :class:`agno.agent.Agent` is constructed so the rest of the
codebase (CLI, examples, future API server) stays thin and consistent.
"""

from __future__ import annotations

import os
from typing import Any, Iterable

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv


load_dotenv()


DEFAULT_MODEL_ID = os.getenv("AGENT_MODEL_ID", "gpt-4o-mini")
DEFAULT_AGENT_NAME = os.getenv("AGENT_NAME", "AgentProject")

DEFAULT_INSTRUCTIONS: tuple[str, ...] = (
    "You are a helpful, concise assistant.",
    "Prefer bullet points and short paragraphs over walls of text.",
    "When you are uncertain, say so explicitly instead of guessing.",
)


def build_agent(
    *,
    name: str = DEFAULT_AGENT_NAME,
    model_id: str = DEFAULT_MODEL_ID,
    instructions: Iterable[str] = DEFAULT_INSTRUCTIONS,
    tools: list[Any] | None = None,
    markdown: bool = True,
) -> Agent:
    """Build a configured Agno ``Agent``.

    Parameters
    ----------
    name:
        Display name shown in logs and traces.
    model_id:
        OpenAI model id. Defaults to ``AGENT_MODEL_ID`` env var or ``gpt-4o-mini``.
        Requires ``OPENAI_API_KEY`` to be set in the environment.
    instructions:
        System-level guidance for the agent.
    tools:
        Optional list of Agno tool instances. Pass ``None`` for a chat-only agent.
    markdown:
        Whether the agent should format output as markdown.
    """
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key, "
            "or export OPENAI_API_KEY in your shell."
        )

    return Agent(
        name=name,
        model=OpenAIChat(id=model_id),
        instructions=list(instructions),
        tools=tools or [],
        markdown=markdown,
    )
