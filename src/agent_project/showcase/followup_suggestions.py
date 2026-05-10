"""Agent with Followup Suggestions — Agno docs example.

https://docs.agno.com/agents/usage/agent-with-followup-suggestions

Setting ``followups=True`` makes Agno fire a second model call to produce
short, action-oriented prompt suggestions after the main response. Set
``num_followups`` to control how many. To save cost on cloud models, pass
``followup_model=...`` (we keep it on the same model here).
"""

from __future__ import annotations

from agno.agent import Agent

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    build_model,
)


def build_followup_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
    num_followups: int = 3,
) -> Agent:
    """Build an explainer agent that emits followup prompts after each run."""
    return Agent(
        name="FollowupExplainer",
        model=build_model(provider=provider, model_id=model_id),
        followups=True,
        num_followups=num_followups,
    )


def demo() -> None:
    """Reproduce the docs’ ‘What is quantum computing?’ run with followups."""
    agent = build_followup_agent()
    response = agent.run("What is quantum computing?")

    print(response.content)
    print("\nFollowup suggestions:")
    for i, suggestion in enumerate(response.followups or [], 1):
        print(f"  {i}. {suggestion}")


if __name__ == "__main__":
    demo()
