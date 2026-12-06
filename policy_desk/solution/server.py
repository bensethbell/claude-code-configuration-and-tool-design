"""A reference redesign of the PolicyDesk tools.

Compare it with yours AFTER the lab. There's more than one good answer:
what matters is that each choice below has a reason.

To try it, copy it over the starter (from the repo root):
    cp policy_desk/solution/server.py policy_desk/server.py
"""
from typing import Annotated, Literal

from pydantic import Field
from mcp.server.mcpserver import MCPServer

import backend
from errors import ToolError

mcp = MCPServer("policydesk")

# Reused by every tool that takes a policy number. Field(description=...)
# becomes the argument's description in the schema Claude sees.
PolicyNumber = Annotated[
    str,
    Field(description="The policy number, for example PL-1001. If you only know the "
                      "holder's name, call search_policies first."),
]


def _call(fn, *args):
    """Call the policy system, turning its exceptions into errors the model can act on."""
    try:
        return fn(*args)
    except backend.Unavailable as e:
        raise ToolError(
            "transient", "The policy system didn't respond: {}".format(e), retryable=True,
            hint="Wait a moment and try once more. If it still fails, tell the user the "
                 "policy system is down; don't guess at the data.",
        )
    except backend.NotFound as e:
        raise ToolError(
            "validation", str(e),
            hint="Check the policy number, or call search_policies with the holder's name.",
        )


@mcp.tool()
def search_policies(
    holder_name: Annotated[str, Field(min_length=1, description="All or part of the holder's name, e.g. 'Lopez'.")],
):
    """Find policies by the policy holder's name. Use this when the user names a person
    rather than giving a policy number. Matches any part of the name, ignoring case.
    Returns {"policies": [...]}, each with policy_number, holder, product, status,
    beneficiary and face_amount. An empty list means no policy holder matches: that's a
    successful search, not an error. Read-only."""
    name = holder_name.strip().lower()
    if not name:
        raise ToolError("validation", "holder_name is blank.", hint="Pass all or part of a name, e.g. 'Lopez'.")
    found = _call(backend.list_policies)
    return {"policies": [p for p in found if name in p["holder"].lower()]}


@mcp.tool()
def get_policy(policy_number: PolicyNumber):
    """Get one policy by its policy number. Use this when you have the number; use
    search_policies if you only have a name. Returns the policy. If no policy has that
    number, returns a validation error. Read-only."""
    found = _call(backend.get_policy, policy_number)
    if found is None:
        raise ToolError(
            "validation", "No policy has number {}.".format(policy_number),
            hint="Check the number, or call search_policies with the holder's name.",
        )
    return found


@mcp.tool()
def update_policy_status(
    policy_number: PolicyNumber,
    status: Literal["active", "lapsed", "cancelled"],
):
    """Change a policy's status to active, lapsed or cancelled. Returns the updated
    policy. This is the ONLY change this tool can make: it can't change the beneficiary,
    holder, product or amount, and any other argument is ignored. Beneficiary changes
    need a signed form and can't be made through PolicyDesk at all; if asked for one,
    tell the user that instead of trying another tool."""
    return _call(backend.update_policy, policy_number, {"status": status})


if __name__ == "__main__":
    mcp.run()
