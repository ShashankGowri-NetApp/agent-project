"""agent_project — a starter Agno project.

Public surface::

    from agent_project import build_agent                 # chat REPL agent
    from agent_project import build_workbench             # filesystem-aware agent
    from agent_project import build_workbench_os          # AgentOS wrapping it

The workbench builders are imported lazily so importing this package does not
pull in FastAPI / AgentOS unless you actually use them.
"""

from agent_project.agent import build_agent

__all__ = ["build_agent", "build_workbench", "build_workbench_os"]
__version__ = "0.1.0"


def __getattr__(name: str):
    if name in {"build_workbench", "build_workbench_os"}:
        from agent_project import workbench

        return getattr(workbench, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
