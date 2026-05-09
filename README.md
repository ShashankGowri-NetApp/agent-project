# agent-project

A starter Python project for building AI agents with [Agno](https://docs.agno.com) and OpenAI.

## Project layout

```
agent-project/
├── .env.example           # Example environment variables (copy to .env)
├── .gitignore
├── README.md
├── requirements.txt       # Runtime dependencies
├── src/
│   └── agent_project/
│       ├── __init__.py
│       ├── agent.py       # Agent factory / definitions
│       └── main.py        # CLI entry point (interactive REPL)
└── examples/
    └── web_search.py      # Agent with DuckDuckGo web-search tool
```

A `src/` layout is used so the package is only importable after installation
(via the venv), which is the same way it will behave in production.

## Prerequisites

- Python 3.10 or newer (project is developed against Python 3.13)
- An OpenAI API key

## Setup

```bash
cd /Users/sg77127/Repositories/agent-project

python3.13 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
# edit .env and set OPENAI_API_KEY=sk-...
```

## Run the agent

Interactive REPL:

```bash
python -m agent_project.main
```

Single-shot prompt:

```bash
python -m agent_project.main "Share a 2 sentence horror story."
```

Web-search example:

```bash
python examples/web_search.py
```

## Configuration

All configuration is read from environment variables (loaded from `.env` via
`python-dotenv`). The defaults live in `src/agent_project/agent.py`:

| Variable          | Default        | Description                           |
| ----------------- | -------------- | ------------------------------------- |
| `OPENAI_API_KEY`  | (required)     | API key from https://platform.openai.com |
| `AGENT_MODEL_ID`  | `gpt-4o-mini`  | OpenAI model id                       |
| `AGENT_NAME`      | `AgentProject` | Display name for the agent            |

## Next steps

- Add custom tools in `src/agent_project/` and pass them to the `Agent`.
- Explore Agno's [agent guide](https://docs.agno.com/agents/usage/agent-with-tools)
  and [tools catalog](https://docs.agno.com/tools/toolkits/overview).
- Wire up structured outputs, memory, or multi-agent teams as needed.
