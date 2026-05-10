"""Agno-docs ‘Agents’ showcase: one builder per documented example.

Each submodule corresponds to a section of https://docs.agno.com/agents/overview
and exposes:

- ``build_*_agent(...)`` — constructs the configured Agent.
- ``demo()`` — runs the docs’ interaction script end-to-end.

The CLI wires them up via ``python -m agent_project.main showcase <name>``.
Submodules are imported lazily so heavy optional dependencies (LanceDB,
yfinance, ...) are only required for the showcases that actually use them.
"""

from __future__ import annotations

import importlib
from typing import Callable


SHOWCASES: dict[str, tuple[str, str]] = {
    "tools": (
        "Agent with Tools (HackerNews research)",
        "agent_project.showcase.tools",
    ),
    "knowledge": (
        "Agent with Knowledge (Agentic RAG over a Thai-recipes PDF)",
        "agent_project.showcase.knowledge",
    ),
    "memory": (
        "Agent with Memory (per-user preferences across sessions)",
        "agent_project.showcase.memory",
    ),
    "storage": (
        "Agent with Storage (multi-turn session continuity)",
        "agent_project.showcase.storage",
    ),
    "structured-output": (
        "Agent with Structured Output (Pydantic StockAnalysis)",
        "agent_project.showcase.structured_output",
    ),
    "followup-suggestions": (
        "Agent with Followup Suggestions (followups=True)",
        "agent_project.showcase.followup_suggestions",
    ),
}


def get_demo(name: str) -> Callable[[], None]:
    """Resolve a showcase name to its ``demo()`` callable, importing lazily."""
    if name not in SHOWCASES:
        raise KeyError(
            f"Unknown showcase {name!r}. "
            f"Available: {', '.join(sorted(SHOWCASES))}."
        )
    _, module_path = SHOWCASES[name]
    return importlib.import_module(module_path).demo


__all__ = ["SHOWCASES", "get_demo"]
