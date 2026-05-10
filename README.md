# agent-project

A starter Python project for building AI agents with [Agno](https://docs.agno.com) and OpenAI.

## Project layout

```
agent-project/
├── .env.example           # Example environment variables (copy to .env)
├── .gitignore
├── README.md
├── pyproject.toml         # Build config + console script entry point
├── requirements.txt       # Runtime dependencies (consumed by pyproject.toml)
├── src/
│   └── agent_project/
│       ├── __init__.py
│       ├── agent.py       # Chat agent factory (build_agent)
│       ├── workbench.py   # Workbench agent + AgentOS server
│       └── main.py        # CLI entry point (REPL / single-shot / serve)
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
pip install -e .          # installs agent_project + deps from requirements.txt

cp .env.example .env
# edit .env and set OPENAI_API_KEY=sk-...
```

The editable install (`-e .`) is what makes `import agent_project` work from
anywhere — without it you'll see `ModuleNotFoundError: No module named
'agent_project'` because the package lives under `src/`.

To also install the dev tools (Ruff for lint/format, Mypy for type checking):

```bash
pip install -e ".[dev]"

ruff check .            # lint
ruff format .           # auto-format
mypy src                # static type checking
```

The Ruff config lives in `pyproject.toml` under `[tool.ruff]`.

## Run the agent

Interactive REPL (any of these work):

```bash
agent-project                     # console script installed by pyproject.toml
python -m agent_project.main      # equivalent module invocation
```

Single-shot prompt:

```bash
agent-project "Share a 2 sentence horror story."
```

## Run the Workbench (AgentOS server)

The Workbench agent has a `Workspace` tool scoped to the project root —
read/list/search are auto-allowed; write/edit/move/delete/shell prompt for
confirmation. It's served via AgentOS as a FastAPI app.

```bash
agent-project serve                       # http://localhost:7777
agent-project serve --port 8000 --reload
```

Sessions are persisted to `tmp/workbench.db` (separate from the chat agent's
`tmp/agno.db`) so you can wipe one without affecting the other.

## Web-search example

```bash
python examples/web_search.py
```

## Configuration

All configuration is read from environment variables (loaded from `.env` via
`python-dotenv`). The defaults live in `src/agent_project/agent.py`:

| Variable              | Default                                | Description                              |
| --------------------- | -------------------------------------- | ---------------------------------------- |
| `OPENAI_API_KEY`      | (required)                             | API key from https://platform.openai.com |
| `AGENT_MODEL_ID`      | `gpt-4o-mini`                          | OpenAI model id (chat agent)             |
| `AGENT_NAME`          | `AgentProject`                         | Display name for the chat agent          |
| `AGENT_DB_FILE`       | `<repo>/tmp/agno.db`                   | Chat agent's SQLite session store (parent dir auto-created; `tmp/` and `*.db` are git-ignored) |
| `WORKBENCH_NAME`      | `Workbench`                            | Display name for the Workbench agent     |
| `WORKBENCH_MODEL_ID`  | falls back to `AGENT_MODEL_ID`         | OpenAI model id for the Workbench        |
| `WORKBENCH_DB_FILE`   | `<repo>/tmp/workbench.db`              | Workbench's SQLite session store         |
| `WORKBENCH_WORKSPACE` | `<repo>`                               | Directory the `Workspace` tool can touch |
| `AGENT_OS_HOST`       | `localhost`                            | Bind host for `serve` (consumed by Agno) |
| `AGENT_OS_PORT`       | `7777`                                 | Bind port for `serve` (consumed by Agno) |

## Next steps

- Add custom tools in `src/agent_project/` and pass them to the `Agent`.
- Explore Agno's [agent guide](https://docs.agno.com/agents/usage/agent-with-tools)
  and [tools catalog](https://docs.agno.com/tools/toolkits/overview).
- Wire up structured outputs, memory, or multi-agent teams as needed.
