"""agent_project — a starter Agno agent.

Public surface:

    from agent_project import build_agent

`build_agent()` returns a configured ``agno.agent.Agent`` ready to be invoked
via ``agent.run(...)`` or ``agent.print_response(...)``.
"""

from agent_project.agent import build_agent

__all__ = ["build_agent"]
__version__ = "0.1.0"
