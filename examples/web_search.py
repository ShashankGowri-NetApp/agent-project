"""Example: an agent that can browse the web via DuckDuckGo.

Run from the project root with the venv active:

    python examples/web_search.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from agno.tools.duckduckgo import DuckDuckGoTools  # noqa: E402

from agent_project.agent import build_agent  # noqa: E402


def main() -> None:
    agent = build_agent(
        name="WebSearchAgent",
        instructions=(
            "You are a research assistant.",
            "Use the DuckDuckGo tools to look up fresh information when needed.",
            "Cite sources inline as markdown links.",
        ),
        tools=[DuckDuckGoTools()],
    )

    agent.print_response(
        "Summarize the top 3 trending AI news stories today, with links.",
        stream=True,
    )


if __name__ == "__main__":
    main()
