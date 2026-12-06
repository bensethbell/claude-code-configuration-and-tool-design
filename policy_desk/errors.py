"""ToolError: the error your tools raise when the model should hear why.

You don't need to edit this file. Raise it from a tool like this:

    raise ToolError(
        "transient",                                      # the category
        "The policy system didn't respond.",              # what went wrong
        retryable=True,                                   # could the same call work later?
        hint="Try once more, then tell the user it's down.",  # what to do instead
    )

The model receives it with MCP's isError flag set, as:

    {"errorCategory": ..., "isRetryable": ..., "message": ..., "hint": ...}

Any other exception that escapes a tool reaches the model only as
"Error executing tool <name>", with no reason at all.
"""
import json

from mcp.server.mcpserver.exceptions import ToolError as SDKToolError

CATEGORIES = {
    "transient": "the service failed or timed out; the same call may work later",
    "validation": "the input was wrong; retrying it unchanged will fail again",
    "business": "the request breaks a rule or isn't supported; explain it, don't retry",
    "permission": "the caller isn't allowed to do this; retrying won't help",
}


class ToolError(SDKToolError):
    def __init__(self, category, message, retryable=False, hint=None):
        if category not in CATEGORIES:
            raise ValueError(
                "ToolError category {!r} isn't valid. Use one of: {}.".format(
                    category, ", ".join(CATEGORIES)
                )
            )
        error = {"errorCategory": category, "isRetryable": retryable, "message": message}
        if hint:
            error["hint"] = hint
        super().__init__(json.dumps(error))
