# PolicyDesk

A tiny stand-in for an insurance company's policy system, used in Lab A.
Everything in it is made up. It needs Python 3.10 or later and one
package, the MCP SDK (`pip install -r policy_desk/requirements.txt`).

| File | What it is | Do you edit it? |
|---|---|---|
| `server.py` | The MCP server. Each `@mcp.tool()` function is a tool Claude can call | **Yes**, this is the lab |
| `backend.py` | The "policy system" the tools call. Stores data in `policy_store.json` | No: treat it as someone else's system |
| `errors.py` | `ToolError`, for errors the model can act on | No |
| `cli.py` | Shows exactly what Claude sees, and runs the tools without MCP | No |
| `tests/` | Tests for `backend.py` | You add some |
| `solution/` | A reference redesign of `server.py`. Look *after* the lab | No |

From the repo root, with the virtual environment active:

```
python policy_desk/backend.py reset                  # put the demo data back
python policy_desk/backend.py show                   # see every policy and claim
python -m unittest discover -s policy_desk/tests -v  # run the tests
python policy_desk/cli.py list                       # see the tools exactly as Claude does
touch policy_desk/.offline                           # simulate an outage (rm to end it)
```

On Windows, use `type nul > policy_desk\.offline` to create the outage file.
