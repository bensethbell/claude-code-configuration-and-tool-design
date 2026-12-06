# Claude Code Configuration and Tool Design: Quick Reference

*Keep this open in a tab. One page, no fluff.*

## Configuring Claude Code

| Put it in | When it loads | Use for |
|---|---|---|
| `CLAUDE.md` (repo root) | Every session | Commands, conventions everyone needs |
| `~/.claude/CLAUDE.md` | Every session, only you | Personal preferences (not shared) |
| `.claude/rules/x.md` with `paths:` | When matching files are touched | Conventions for a file type |
| `.claude/skills/x/SKILL.md` | When you type `/x`, or when Claude decides it fits | Shared workflows; `context: fork`, `allowed-tools`, `argument-hint`, `disable-model-invocation: true` (only you can start it) |
| `.claude/commands/x.md` | When you type `/x` | The older format for the same thing. Still works; use a skill for new work |

`@path/to/file` in `CLAUDE.md` imports another file. `/memory` shows what loaded.

## Designing a tool

A tool description should answer: what it does, when to use it instead
of another tool, what it needs, and what it returns.

- One tool per job, named `verb_noun`. Split vague "do anything" tools.
- With the MCP SDK, `@mcp.tool()` builds the tool from the function: name,
  docstring (description), type hints (schema). No default = required;
  `Literal[...]` = fixed values; `Annotated[str, Field(min_length=1)]`.
  Unknown arguments are silently ignored, without an error.
- Return a dict (`{"policies": [...]}`), not a bare list: an empty list
  reaches the model as nothing at all.
- SDK 2.x: `from mcp.server.mcpserver import MCPServer` (FastMCP was renamed).
- An empty result is a success, not an error. A missing id *is* an error.
- Errors come back with `isError` set and a category:

| Category | Means | Retry? |
|---|---|---|
| `transient` | Timeout, service down | Yes, the same call |
| `validation` | Bad input | No; fix the input |
| `business` | Breaks a rule, or unsupported | No; explain to the user |
| `permission` | Not allowed | No |

```
claude mcp add --scope project <name> -- <command>   # writes .mcp.json (shared)
/mcp                                                  # status of servers
```
`claude --tools ""` starts a session with no built-in tools, only MCP tools: how a
deployed agent sees your tools.

Scopes: `local` (you, this project), `project` (`.mcp.json`, in git),
`user` (you, every project). Put secrets in `${ENV_VARS}`, not in `.mcp.json`.

**Tools vs. skills:** tools are what an agent *can* do; a skill is *how
your team wants it done*. A skill's `allowed-tools` can list MCP tools
(`mcp__<server>__<tool>`) to pre-approve them.

**CI:** `claude -p "<prompt>" --output-format json --json-schema "<schema>" --allowedTools ...`
Review with a fresh session, not the one that wrote the code.
