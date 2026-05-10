"""Example: an agent that can browse the web via DuckDuckGo.

Run with the venv active (after `pip install -e .`):

    python examples/web_search.py
"""

from __future__ import annotations

from agno.tools.duckduckgo import DuckDuckGoTools

from agent_project.agent import build_agent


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
