"""CLI entry point.

Usage:
    python -m agent_project.main                       # interactive chat REPL
    python -m agent_project.main "your prompt"         # single-shot chat
    python -m agent_project.main serve [args]          # serve Workbench via AgentOS
    python -m agent_project.main serve --showcase      # federate all 6 showcase agents on one AgentOS
    python -m agent_project.main showcase --list       # list Agno-docs Agents showcases
    python -m agent_project.main showcase <name>       # run a specific showcase

`serve` accepts ``--host``, ``--port``, ``--reload`` (or use the
``AGENT_OS_HOST`` / ``AGENT_OS_PORT`` env vars), plus ``--showcase`` to swap
the served agent set and ``--no-populate-knowledge`` to skip the recipes-PDF
ingest on warm restarts.

`showcase` mirrors the examples in the Agno docs ‘Agents’ section
(https://docs.agno.com/agents/overview), one builder per documented pattern:
``tools``, ``knowledge``, ``memory``, ``storage``, ``structured-output``,
``followup-suggestions``.
"""

from __future__ import annotations

import argparse
import sys

from agent_project.agent import build_agent


def _run_single(prompt: str) -> int:
    agent = build_agent()
    agent.print_response(prompt, stream=True)
    return 0


def _run_repl() -> int:
    agent = build_agent()
    print(f"{agent.name} ready. Type a prompt, or 'exit' / Ctrl-D to quit.\n")

    while True:
        try:
            prompt = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit", ":q"}:
            return 0

        agent.print_response(prompt, stream=True)
        print()


def _run_serve(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-project serve",
        description=(
            "Serve the Workbench (default) or the federated showcase "
            "AgentOS via FastAPI + uvicorn."
        ),
    )
    parser.add_argument(
        "--showcase",
        action="store_true",
        help=(
            "Serve all six Agno-docs showcase agents on one AgentOS instead "
            "of the single Workbench agent."
        ),
    )
    parser.add_argument(
        "--no-populate-knowledge",
        dest="populate_knowledge",
        action="store_false",
        help=(
            "Skip the Thai-recipes PDF ingest on the knowledge showcase agent. "
            "Useful for fast restarts once the LanceDB index is already built. "
            "Only affects --showcase."
        ),
    )
    parser.set_defaults(populate_knowledge=True)
    parser.add_argument(
        "--host",
        default=None,
        help="bind address (default: localhost; env: AGENT_OS_HOST)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="port (default: 7777; env: AGENT_OS_PORT)",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="enable uvicorn auto-reload (development)",
    )
    args = parser.parse_args(argv)

    # Imported lazily so the chat REPL doesn't pay for AgentOS / FastAPI imports
    # on every invocation.
    if args.showcase:
        from agent_project.showcase.agent_os import build_showcase_os

        agent_os = build_showcase_os(populate_knowledge=args.populate_knowledge)
    else:
        from agent_project.workbench import build_workbench_os

        agent_os = build_workbench_os()

    serve_kwargs: dict = {}
    if args.host is not None:
        serve_kwargs["host"] = args.host
    if args.port is not None:
        serve_kwargs["port"] = args.port
    if args.reload:
        serve_kwargs["reload"] = True

    agent_os.serve(app=agent_os.get_app(), **serve_kwargs)
    return 0


def _run_showcase(argv: list[str]) -> int:
    # Imported lazily so the chat REPL doesn't pay for showcase resolution
    # on every invocation.
    from agent_project.showcase import SHOWCASES, get_demo

    parser = argparse.ArgumentParser(
        prog="agent-project showcase",
        description=(
            "Run an example from the Agno docs ‘Agents’ section "
            "(https://docs.agno.com/agents/overview)."
        ),
    )
    parser.add_argument(
        "name",
        nargs="?",
        help=f"Showcase name. One of: {', '.join(sorted(SHOWCASES))}.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available showcases and exit.",
    )
    args = parser.parse_args(argv)

    if args.list or not args.name:
        print("Available showcases:\n")
        width = max(len(name) for name in SHOWCASES)
        for name, (description, _) in sorted(SHOWCASES.items()):
            print(f"  {name:<{width}}  {description}")
        print("\nRun one with: python -m agent_project.main showcase <name>")
        return 0 if args.list else 2

    try:
        demo = get_demo(args.name)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    demo()
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if argv and argv[0] == "serve":
        return _run_serve(argv[1:])
    if argv and argv[0] == "showcase":
        return _run_showcase(argv[1:])
    if argv:
        return _run_single(" ".join(argv))
    return _run_repl()


if __name__ == "__main__":
    raise SystemExit(main())
