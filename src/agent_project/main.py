"""CLI entry point.

Usage:
    python -m agent_project.main                 # interactive REPL
    python -m agent_project.main "your prompt"   # single-shot
"""

from __future__ import annotations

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


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if argv:
        return _run_single(" ".join(argv))
    return _run_repl()


if __name__ == "__main__":
    raise SystemExit(main())
