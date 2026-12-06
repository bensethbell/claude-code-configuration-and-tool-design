# Claude Code Configuration and Tool Design: Pre-Work

Please complete before the course. It's hands-on from the first hour, so
setup problems on the day take time away from the exercises.

## Laptop and network

- A laptop where you can install software and run local commands.
- A network that lets Claude Code reach your model provider (your team's
  Claude Code setup, such as Amazon Bedrock).
- Access to PyPI (Python's package index), to install the `mcp` package,
  and to astral.sh and GitHub downloads, which `uv` uses to install itself
  and a Python version. If your network blocks any of these, tell us
  before the course.

## Software

- **Claude Code** (the CLI), installed and signed in, with working access
  to **Haiku, Sonnet and Opus**.
- **Git**, with access to clone the lab repo:
  https://github.com/bensethbell/claude-code-configuration-and-tool-design
- **Python 3.9 or later, with pip.**
- **uv**, a Python tool that installs the Python version the lab needs, so
  you don't have to upgrade your own. Install it with `pip install uv`.
  If that fails, use the installer:
  `curl -LsSf https://astral.sh/uv/install.sh | sh` (Mac or Linux) or
  `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
  (Windows).
- **A terminal that can open two tabs or windows.**
- **A code editor.** VS Code is common; any editor works.

## Self-check (10 minutes)

```
claude --version
python3 --version
pip3 --version
uv --version
git --version
```

All five should print a version number. Then check model access, one at a
time:

```
claude -p "Say hi" --model haiku
claude -p "Say hi" --model sonnet
claude -p "Say hi" --model opus
```

Each should reply. If one fails, send us the error message before the
course.

## Questions for your team before the course

- Is Claude Code allowed to run **local MCP servers** (a tool server that
  runs on your own laptop, built with the `mcp` Python package)? The lab
  uses one. If not, the lab has a version that works without MCP.
- Are Haiku, Sonnet and Opus all enabled for your Claude Code setup?
