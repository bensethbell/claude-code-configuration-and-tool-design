---
name: policydesk-tools
description: Look up and change insurance policies in PolicyDesk (search policies, read a policy, change its status). Use whenever the user asks about PolicyDesk policies or policy holders.
allowed-tools: Bash(python policy_desk/cli.py *)
---

# PolicyDesk tools (command-line fallback)

PolicyDesk's tools are run with a script, from the repo root.

1. First, see what the tools are and what arguments they take:

   ```
   python policy_desk/cli.py list
   ```

   Read each tool's description and inputSchema, and choose tools from
   those descriptions exactly as you would for tools given to you directly.

2. Run a tool with its arguments as one JSON object, in single quotes:

   ```
   python policy_desk/cli.py call <tool_name> '<json arguments>'
   ```

3. Read the output. Exit code 0 means success and the output is the
   result. Exit code 1 means the tool returned an error. If the error
   includes errorCategory (transient, validation, business or
   permission), isRetryable and hint, follow the hint, and only retry if
   isRetryable is true.

Never read or edit policy_desk/policy_store.json, backend.py or
server.py to get around a tool. Use only this script.
