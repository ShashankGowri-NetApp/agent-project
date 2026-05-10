"""Agent with Tools — Agno docs example.

https://docs.agno.com/agents/usage/agent-with-tools

Adapts the canonical ``HackerNewsTools`` example to use this project's
provider-switchable model factory (see :func:`agent_project.agent.build_model`).
"""

from __future__ import annotations

from agno.agent import Agent

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    build_model,
)


def build_tools_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
) -> Agent:
    """Build a research agent that browses Hacker News."""
    from agno.tools.hackernews import HackerNewsTools

    return Agent(
        name="HackerNewsResearcher",
        model=build_model(provider=provider, model_id=model_id),
        tools=[HackerNewsTools()],
        instructions="Write a report on the topic.",
        markdown=True,
    )


def demo() -> None:
    """Reproduce the docs’ ‘Trending AI startups’ run."""
    agent = build_tools_agent()
    agent.print_response("Trending AI startups on Hacker News", stream=True)


if __name__ == "__main__":
    demo()
