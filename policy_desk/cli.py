"""See what Claude sees, and run the PolicyDesk tools without MCP.

    python policy_desk/cli.py list
        Print every tool exactly as Claude receives it: its name,
        description and input schema, built by the MCP SDK from the
        @mcp.tool() functions in server.py.

    python policy_desk/cli.py call <tool_name> '<json arguments>'
        Run one tool. Prints its result. Exit code 1 means the tool
        returned an error (the error is still printed).

Example:

    python policy_desk/cli.py call policy '{"id": "PL-1001"}'

This is also the fallback for environments where MCP servers are turned
off: Claude runs this script through its Bash tool, guided by the skill
in fallback/SKILL.md, and gets the same tools and the same errors.
"""
import asyncio
import json
import sys

from server import mcp


async def list_tools():
    tools = await mcp.list_tools()
    return [
        {"name": t.name, "description": t.description, "inputSchema": t.input_schema}
        for t in tools
    ]


async def call(name, args):
    result = await mcp.call_tool(name, args)
    texts = [c.text for c in result.content if getattr(c, "text", None) is not None]
    if not texts:
        return "(no content)"
    return texts[0] if len(texts) == 1 else "[\n" + ",\n".join(texts) + "\n]"


def main(argv):
    if argv[:1] == ["list"]:
        print(json.dumps(asyncio.run(list_tools()), indent=2))
        return 0

    if len(argv) in (2, 3) and argv[0] == "call":
        try:
            args = json.loads(argv[2]) if len(argv) == 3 else {}
        except ValueError:
            print('Arguments must be valid JSON, for example \'{"policy_number": "PL-1001"}\'.')
            return 1
        try:
            print(asyncio.run(call(argv[1], args)))
            return 0
        except Exception as e:  # the SDK raises the error the model would see
            print(str(e))
            return 1

    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
