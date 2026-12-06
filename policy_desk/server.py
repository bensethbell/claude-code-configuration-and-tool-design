"""The PolicyDesk MCP server: this is the file you edit in Lab A.

Each function marked @mcp.tool() is a tool Claude can call. The MCP SDK
builds what Claude sees from the function itself:

- the function's name becomes the tool's name,
- its docstring becomes the tool's description,
- its arguments and type hints become the tool's input schema.

Claude never sees the code inside the function, only those three things.
To see exactly what Claude gets, run:

    python policy_desk/cli.py list

The tools below WORK, but they are badly designed on purpose: vague names
and descriptions, tools that do several jobs depending on their
arguments, no limits on what can be passed, and failures that are either
silent or say nothing useful. Your job is to fix the design, not the
plumbing.
"""
from mcp.server.mcpserver import MCPServer

import backend
from errors import ToolError  # noqa: F401  (you'll use this in the lab)

mcp = MCPServer("policydesk")


@mcp.tool()
def policies(q: str = ""):
    """Gets policies."""
    found = backend.list_policies()
    if q:
        found = [p for p in found if q.lower() in p["policy_number"].lower()]
    return found


@mcp.tool()
def policy(id: str = "", data: dict | None = None):
    """Does things with a policy."""
    # No data: look the policy up. With data: update it.
    if not data:
        return backend.get_policy(id)
    return backend.update_policy(id, data)


if __name__ == "__main__":
    mcp.run()
