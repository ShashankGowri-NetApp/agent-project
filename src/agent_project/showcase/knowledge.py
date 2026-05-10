"""Agent with Knowledge — Agno docs Agentic RAG example.

https://docs.agno.com/agents/usage/agent-with-knowledge

Loads a Thai-recipes PDF into a local LanceDB table and lets the agent search
it at runtime. The embedder switches to match ``AGENT_PROVIDER``:

- ``openai`` → ``OpenAIEmbedder("text-embedding-3-small")`` (needs ``OPENAI_API_KEY``)
- ``ollama`` → ``OllamaEmbedder("nomic-embed-text")``
  (run ``ollama pull nomic-embed-text`` first)

Other providers fall back to OpenAI embeddings. Override the embedding model
id with ``AGENT_EMBED_MODEL_ID``.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from agno.agent import Agent

from agent_project.agent import (
    DEFAULT_MODEL_ID,
    DEFAULT_PROVIDER,
    PROJECT_ROOT,
    build_model,
)


RECIPES_PDF_URL = "https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"
LANCEDB_DIR = PROJECT_ROOT / "tmp" / "lancedb"
TABLE_NAME = "thai_recipes"


def _build_embedder(provider: str) -> Any:
    """Pick an embedder model that matches the selected chat provider."""
    provider = provider.lower()
    if provider == "ollama":
        from agno.knowledge.embedder.ollama import OllamaEmbedder

        from agent_project.agent import OLLAMA_HOST

        embed_id = os.getenv("AGENT_EMBED_MODEL_ID", "nomic-embed-text")
        return OllamaEmbedder(id=embed_id, host=OLLAMA_HOST)

    from agno.knowledge.embedder.openai import OpenAIEmbedder

    embed_id = os.getenv("AGENT_EMBED_MODEL_ID", "text-embedding-3-small")
    return OpenAIEmbedder(id=embed_id)


def build_knowledge_agent(
    *,
    provider: str = DEFAULT_PROVIDER,
    model_id: str = DEFAULT_MODEL_ID,
    populate: bool = True,
) -> Agent:
    """Build a Thai-recipes RAG agent backed by LanceDB."""
    from agno.knowledge.knowledge import Knowledge
    from agno.vectordb.lancedb import LanceDb, SearchType

    LANCEDB_DIR.mkdir(parents=True, exist_ok=True)

    knowledge = Knowledge(
        vector_db=LanceDb(
            uri=str(LANCEDB_DIR),
            table_name=TABLE_NAME,
            search_type=SearchType.hybrid,
            embedder=_build_embedder(provider),
        ),
    )

    if populate:
        try:
            knowledge.insert(url=RECIPES_PDF_URL)
        except Exception as exc:  # noqa: BLE001
            # Insert is non-idempotent on some backends; treat re-insert as a no-op.
            print(f"[knowledge] insert skipped: {exc}")

    return Agent(
        name="ThaiRecipesAgent",
        model=build_model(provider=provider, model_id=model_id),
        knowledge=knowledge,
        instructions="Search your knowledge base for Thai recipes. Be concise.",
        markdown=True,
    )


def demo() -> None:
    """Reproduce the docs’ Pad-Thai / green-curry queries."""
    agent = build_knowledge_agent()
    agent.print_response("How do I make Pad Thai?", stream=True)
    agent.print_response(
        "What ingredients do I need for green curry?", stream=True
    )


if __name__ == "__main__":
    demo()
