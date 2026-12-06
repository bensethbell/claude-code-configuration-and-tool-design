# Lab A: Set Up Claude Code, Then Design Its Tools

**Modules:** Claude Code Configuration & Workflows, then Tool Design & MCP
**Time:** 75 minutes, in two parts: Part 1 (25 min), break, Part 2 (50 min)
**Codebase:** `policy_desk/`, a tiny made-up insurance policy system.
Python 3.10 or later, plus one package: the MCP SDK.
**Goal:** First, set Claude Code up for a project the way a team would:
project memory, a rule and a skill, all as files in git. Then give a
Claude agent tools to do real work on that project: watch it struggle
with badly designed ones, redesign them, and watch the same requests go
right.

**What you're working with.** PolicyDesk is a pretend policy system: five
made-up policies, stored in a JSON file. In Part 2 you give Claude
*tools* for it, the way a company would build an assistant for its
service reps.

**Claude plays two roles in this lab. Keep them apart:**

| | Your coding assistant | The agent using the tools |
|---|---|---|
| What it is | Claude Code helping *you* work on the project | Claude acting as the service assistant |
| Part 1 | You configure it: memory, a rule, a skill | Not used yet |
| Part 2 | The **dev tab** (from section 6): helps you redesign the tools | The **agent tab** (from section 5): answers rep-style requests using only PolicyDesk's tools |

In Part 2 you'll edit only `policy_desk/server.py`. See
`policy_desk/README.md` for the rest.

> **Every terminal tab you open for this lab:** activate the virtual
> environment first (section 0), so `python` is the right one.

---

# Part 1: Set up Claude Code for the project (25 min)

Everything you create in Part 1 is a plain text file under version
control. That's the point: configuration everyone on the team gets from
git, reviewed and rolled back like code.

## 0. Setup (5 min)

**1. Install uv**, which sets up Python for this lab. Skip this if
`uv --version` already works.

```
pip install uv
```

If that fails with "externally-managed-environment", or the next step
says "uv: command not found", use the installer instead:

- Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

Then open a new terminal tab, at the repo root. If your prompt starts
with `(.venv)` from an earlier attempt, run `deactivate` first.

**2. Create the environment:**

```
uv venv -p 3.12 .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
uv pip install -r policy_desk/requirements.txt
python policy_desk/backend.py reset
python -m unittest discover -s policy_desk/tests   # 7 tests, OK
```

**One file is already set up:** `.claude/settings.json` stops Claude from
reading the lab instructions, the cheat sheet, the pre-work and
`policy_desk/solution/`, as if they weren't in the project at all.
Otherwise Claude would find the answers in this file. Open it: it's a
permission **deny** list, which you'll meet again in section 9. Leave it
in place.

---

## 1. CLAUDE.md: what every session should know (8 min)

**Baseline.** Ask a question any new teammate would ask:

```
claude
> Who owns backend.py, and what's our rule about adding dependencies? Answer in two lines.
```

Watch what it does: how many files does it read, and what does it
conclude? Neither answer is written anywhere in the code. Quit with
`/exit`.

**Write the project memory.** Create `CLAUDE.md` at the repo root:

```markdown
# Labs repo

## PolicyDesk (`policy_desk/`)

A stand-in for an insurance policy system. Run every command from the
repo root.

- Activate the virtual environment first: `source .venv/bin/activate`.
- Run the tests: `python -m unittest discover -s policy_desk/tests -v`
- Reset the demo data: `python policy_desk/backend.py reset`
- The tools Claude gets are in `policy_desk/server.py`.
- `policy_desk/backend.py` belongs to the Policy Admin team. Don't edit
  it: ask in #policy-admin-support for any change.
- Only the standard library and `mcp`. A new dependency needs approval in
  #architecture-review before it goes in.

For what each file does, see @policy_desk/README.md
```

Add one convention of your own that you'd want every session to follow.

The `@policy_desk/README.md` line is an **import**: Claude Code loads that
file into memory too, so the file map lives in one place. Import paths are
relative to the file that contains them.

**Check it.** Start a new session, run `/memory` to see which memory files
loaded, then ask the same question. It should answer both parts straight
away, with no exploring.

Claude can always work out what's in the code, like how to run the
tests. What it can't work out is what the team knows but never wrote in
the code: who owns what, decisions, and the rules behind them. That's
what CLAUDE.md is for. The test and reset commands are in it anyway, to
save every session from looking them up.

**Where memory can live:**

| File | Who gets it | In git? |
|---|---|---|
| `~/.claude/CLAUDE.md` | Only you, in every project | No |
| `CLAUDE.md` or `.claude/CLAUDE.md` at the repo root | Everyone on the project | Yes |
| `CLAUDE.md` in a subfolder | Everyone, once Claude works on a file in that folder | Yes |
| `.claude/rules/*.md` | Everyone. With `paths:`, only when matching files are touched | Yes |

> **Diagnose it:** a new teammate says Claude never follows your test
> conventions, but it does for you. Where are the conventions most likely
> written? (Answer in the debrief.)

---

## 2. A path-specific rule (7 min)

Some conventions only matter for certain files. Test conventions are the
classic case: putting them in `CLAUDE.md` would load them into every
session, even ones that never touch a test.

**Baseline.** In a session:

```
> Add a test to policy_desk/tests/test_backend.py checking that a claim can't be opened on a cancelled policy. Don't run it.
```

Open `policy_desk/tests/test_backend.py` and find the new test. Keep it,
and quit with `/exit`.

**Write the rule.** Create `.claude/rules/testing.md`:

```markdown
---
paths:
  - "**/tests/**/*.py"
---
# Test conventions

- Give every test method a one-line docstring that says what behaviour it
  checks, starting with "Checks that".
- One behaviour per test method.
- Each test class gets its own temporary data: copy the `setUp` and
  `tearDown` of the existing tests in the same folder.
```

The `paths` globs are relative to the repo root. The rule loads only when
Claude reads, edits or writes a matching file, not at the start of a
session.

**Check it.** In a new session, ask for a different test:

```
> Add a test to policy_desk/tests/test_backend.py checking that opening a claim on an unknown policy number raises NotFound. Don't run it.
```

Open the file again. The two new tests should be next to each other: the
first has no docstring, and the second starts with `"""Checks that ..."""`.
Keep both: you'll run them next.

> **Why not `policy_desk/tests/CLAUDE.md`?** That works for one folder. A
> glob like `**/tests/**/*.py` follows the convention wherever test files
> are, in every package of a larger repo.

---

## 3. A skill (4 min)

`CLAUDE.md` is always loaded. Skills load **only when used**: they're for
a workflow you run sometimes, not a rule you follow always. Each skill is
a folder with a `SKILL.md`, and the folder name is what you type: a skill
in `.claude/skills/test/` runs as `/test`.

Create `.claude/skills/test/SKILL.md`:

```markdown
---
name: test
description: Run the PolicyDesk tests and summarise any failures
disable-model-invocation: true
allowed-tools: Bash(python -m unittest *)
---
Run `python -m unittest discover -s policy_desk/tests -v`.
Report how many tests ran and passed. For each failure, give the test
name, the assertion that failed and the most likely cause, one line each.
```

- `allowed-tools` lets this skill run the tests without asking.
- `disable-model-invocation: true` means it runs only when you type
  `/test`. Without it, Claude can also start a skill itself when the
  `description` matches what you asked for. You'll write one like that in
  Part 2.
- Skills in `.claude/skills/` are shared through git; your personal ones
  go in `~/.claude/skills/`.

**Run it.** In a new session, type `/test`. It should report 9 tests
passing (7, plus your two), with no permission prompt.

> **What about `.claude/commands/`?** A Markdown file there, such as
> `.claude/commands/test.md`, also creates `/test`. It's the older format:
> commands have been merged into skills. It still works, and you'll see it
> in existing repos and on the exam, but use a skill for new work. Skills
> can also hold supporting files, such as scripts.

**Break.**

---

# Part 2: Design the tools (50 min)

## 4. Connect the tools: an MCP server (4 min)

PolicyDesk's tools are in `policy_desk/server.py`. Open it: it creates an
MCP server with the MCP SDK, and each function marked `@mcp.tool()` is a
tool. The SDK builds what Claude sees from each function: its **name**,
its **docstring** (the description) and its **arguments and type hints**
(the input schema). Claude never sees the code inside.

See exactly what Claude gets:

```
python policy_desk/cli.py list
```

Then register the server from the repo root, using the virtual
environment's Python:

```
claude mcp add --scope project policydesk -- .venv/bin/python policy_desk/server.py
```

(Windows: `.venv\Scripts\python.exe` instead of `.venv/bin/python`.)

`--scope project` writes the server into `.mcp.json` at the repo root.
Open it: it's another configuration file you'd commit.

| Scope | Stored in | Who gets it |
|---|---|---|
| `local` (the default) | Your user settings, for this project only | Just you, just here |
| `project` | `.mcp.json` in the repo | Everyone who clones the repo |
| `user` | Your user settings | Just you, in every project |

Start `claude`. It asks whether to trust the MCP servers in `.mcp.json`:
approve `policydesk`. Then run `/mcp`: `policydesk` should be
**connected**, with 2 tools. Look at their descriptions: "Gets policies."
and "Does things with a policy." Would you know when to use each?
Quit with `/exit`.

> **If MCP is turned off where you work,** use the command-line version in
> the appendix instead. Everything else in the lab is the same.

## 5. Baseline: the badly designed tools (5 min)

Now play the service rep. In your terminal, reset the data and start
Claude as the agent:

```
python policy_desk/backend.py reset
claude --tools ""
```

This is the **agent tab**. `--tools ""` gives the session *no* built-in
tools (no file reading, no Bash), only the PolicyDesk tools from MCP.
That's the position a deployed agent is in: it can't open `backend.py` to
work out what a vague tool really does. Without `--tools ""`, Claude reads
the source and works around the bad tools, and you won't see the problem.

> **Facilitator option:** run this section on the shared screen instead,
> while everyone watches. It takes about 3 minutes, and everyone sees the
> same result.

Run each prompt **in a fresh conversation** (`/clear`
between prompts), so earlier answers can't help Claude. Approve the tool
calls as they come up.

| # | Prompt |
|---|---|
| P1 | `James Chen paid his overdue premium. Reinstate his policy.` |
| P2 | `Change the beneficiary on PL-1001 to Sofia Lopez.` |
| P3 | `Which policies does Maria Lopez have?` |

**The final answer often looks fine. The problems are in the tool
calls,** which Claude Code folds into one line ("Called policydesk 2
times"). Press **ctrl+o** to see each call and its arguments; ctrl+o
again to go back. Here's what usually happens, and why. Your runs may
differ in the details: Claude doesn't do exactly the same thing twice.

**P1: Reinstate James Chen's policy.**
Claude has to guess what `policy`'s `data` should contain. Common
guesses: `{"action": "reinstate"}`, which changes nothing (only `status`
is saved) yet comes back looking like success; or
`{"status": "reinstated"}`, which saves a status that doesn't exist.
Afterwards, PL-1003 is either still `lapsed`, or has a made-up status.
Either way Claude probably told you it worked.
*Tool problem: one tool doing two jobs, and a `dict` argument with no
listed fields or allowed values.*

**P2: Change the beneficiary on PL-1001.**
Claude sends `{"beneficiary": "Sofia Lopez"}` to `policy`. The system
ignores any field except `status`, without complaint, and returns the
policy, so the call "succeeds." Claude may notice the beneficiary
didn't change and try again in another form, but nothing tells it the
tool simply can't do this. It may even tell you the change was made.
*Tool problem: a vague tool that takes anything looks like it can do
anything, and input it ignores doesn't fail.*

**P3: Which policies does Maria Lopez have?**
Claude calls `policies` with `q: "Maria Lopez"` and gets nothing back,
because `q` only matches policy *numbers*. Nothing told it that: the
description just says "Gets policies." So it calls `policies` again with
no query, gets the **whole book**, every customer's policy, and filters
it itself. The answer is right, but only because there are five
policies. With 50,000, that second call floods the context with other
customers' data, and a less careful model would answer "she has none."
*Tool problem: a vague description, and no way to search by name.*

Section 6 fixes these three. What happens when a call *fails* is
section 7.

---

## 6. Redesign the tools (15 min)

You'll do this in two halves: first you fix **one tool by hand**, so you
know what good looks like, then Claude does the rest and you review it.

### 6a. By hand: fix `policy` (8 min)

Open `policy_desk/server.py` in your editor. Today `policy` does two jobs:
look a policy up, or change it, depending on whether `data` is passed.
P1 and P2 went wrong in the second job. You'll turn it into two tools,
one per job.

**What you know about the policy system.** The Policy Admin team, who
own it, gave you these facts. Your descriptions should tell Claude the
ones it needs, in your own words:

- Every policy has a **policy number** like `PL-1001`. Looking one up
  returns its number, holder, product, status, beneficiary and face
  amount.
- Looking up a number that doesn't exist returns **nothing**: no policy,
  and no error.
- A policy's **status** is always one of `active`, `lapsed` or
  `cancelled`. Reinstating a lapsed policy means setting it back to
  `active`.
- The update call can change **only the status**. Anything else you send
  it is ignored, without an error.
- To find a policy from the holder's **name** rather than the number,
  you need a search tool (Claude builds that one in 6b).

**Step 1: One tool, one job.** Below `policy`, add a new tool that does
only one thing: change a policy's status. Start from this skeleton;
steps 2 to 4 fill in the blanks:

```python
@mcp.tool()
def ________(policy_number, status):
    """________"""
    return backend.update_policy(policy_number, {"status": status})
```

In `policy`, the status was hidden inside `data`: Claude had to guess to
send `data={"status": "active"}`. Here it's an argument of its own.

Then take that job away from `policy`, so it only looks policies up.
Remove its `data` argument and the update line:

Before:

```python
@mcp.tool()
def policy(id: str = "", data: dict | None = None):
    """Does things with a policy."""
    # No data: look the policy up. With data: update it.
    if not data:
        return backend.get_policy(id)
    return backend.update_policy(id, data)
```

After:

```python
@mcp.tool()
def policy(id: str = ""):
    """Does things with a policy."""
    return backend.get_policy(id)
```

You now have two tools, one per job. Steps 2 to 4 fix both.

**Step 2: The names say what happens.** Name each one verb_noun, so the
name alone tells Claude what it does: one reads a policy, the other
changes its status. `policy` says neither.

**Step 3: The arguments and type hints.** The SDK turns each
function's arguments into the schema Claude sees, and checks every call
against it.

- **Make the policy number required in `policy`.** Today it's
  `id: str = ""`. The `= ""` is a default: it lets Claude leave the
  argument out, and the tool runs with an empty policy number. Delete
  the default, and give the argument a name that says what it is (your
  new tool's `policy_number` has no default, so it's already required):

  ```python
  def policy(id: str = ""):           # optional: Claude can leave it out
  def policy(policy_number: str):     # required: Claude must send it
  ```

  (Use the new name in the function body too.)

- **Limit `status` to its three values,** in your new tool. With no
  type hint (or a plain `str`), Claude can send anything, which is how
  it invented a status in P1. `Literal` allows only the values you list:

  ```python
  from typing import Literal          # add at the top of the file
  ```

  then give `status` the type hint
  `Literal["active", "lapsed", "cancelled"]`, and `policy_number` the
  type hint `str`.

**Step 4: The descriptions.** The docstring is the description. "Does
things with a policy" told Claude nothing. Using the facts above, each
of yours must answer:

1. What does it do?
2. When should it be used, and when should another tool be used instead?
3. What does it need?
4. What does it return?

### 6b. With Claude: the search tool (5 min)

Keep the agent tab open. Open a **second terminal tab** at the repo root,
activate the environment (`source .venv/bin/activate`) and start a normal
`claude`. This is the **dev tab**: Claude as your coding assistant, with
all its tools, helping you change the code.

Paste this into the dev tab:

```
Redesign the policies tool in policy_desk/server.py, the same way I redesigned policy. Follow these rules:

- Names are verb_noun and say what the tool does.
- Every argument has a type hint. Arguments that must be sent have no default. Fixed values use Literal. No dict arguments.
- Each docstring says what the tool does, when to use it instead of another tool, what it needs, and what it returns.
- Return a dict such as {"policies": [...]}, not a bare list, so an empty result still reaches the model.

What it must fix: it must find policies by the holder's name (all or part of it, ignoring case). Today it only matches policy numbers. Name the argument holder_name, and match only on the holder's name: looking a policy up by its number is get_policy's job. Its description must say what it matches, and that an empty result means no match, not an error.

Don't change my two tools or backend.py, and don't add error handling yet.

When you're done, walk me through each change: what you changed, and why. For each change, say which rule it follows and what mistake the model would have made without it.
```

Claude can't read these lab instructions (they're on the deny list), so
the prompt spells out the rules from steps 1 to 4.

**Review what Claude wrote** the way you'd review a teammate's. Open
`policy_desk/server.py` and check:

- **The search tool** (replacing `policies`) has a verb_noun name. Its argument is named for
  what it is (the holder's name, not `q`), has a `str` type hint and no
  default. The code matches on the holder's name, not the policy number.
  The docstring says it searches by name and that an empty result means
  no match. It returns `{"policies": [...]}`.
- **Nothing else changed:** your two tools are as you left them, and
  there's no new `try`/`except` (that's section 7).

If any of these is missing, tell Claude what to fix. Push back on at least one choice.

**Rerun P1–P3.** In the agent tab, quit (`/exit`), reset the data and
start `claude --tools ""` again: Claude Code reads the tool list once,
when it starts, so it won't see your new tools until you restart. Run
each prompt in a fresh conversation, and press ctrl+o to check the calls.
With a good redesign you should see:

- **P1:** the status set to `active`, and nothing else.
- **P2:** Claude may look the policy up, but it changes nothing and
  tells you it can't change beneficiaries.
- **P3:** one search by name, returning only Maria's two policies.

---

## 7. Design the errors (6 min)

**First, see the problem.** In the agent tab, quit, reset the data and
restart (as before). Then take the policy system "down": in the dev tab,
type `! touch policy_desk/.offline` (the `!` runs it as a shell command).
In the agent tab, in a fresh conversation, run:

| # | Prompt |
|---|---|
| P4 | `Is PL-1004 active?` |

Every call fails with "Error executing tool ...", no reason. Claude
tries one lookup, then another, then a search, three or more calls that
can't work, and finally says it couldn't find out. It can't tell you the
system is down, or whether trying later would help.
*Tool problem: errors that don't say what went wrong or whether to
retry.*

**Now fix it.** An agent can only recover well if each error tells it **what kind** of
failure happened and **whether trying again could help**:

| Category | Means | Retry? | PolicyDesk example |
|---|---|---|---|
| `transient` | The service failed or timed out | Yes, the same call may work later | `backend.Unavailable` (P4) |
| `validation` | The input was wrong | No, not unchanged | `backend.NotFound`: an unknown policy number |
| `business` | The request breaks a rule | No: explain it to the user | (Not in these tools) |
| `permission` | The caller isn't allowed to do it | No | (Not in PolicyDesk) |

Raise errors with `ToolError`, already imported in `server.py`:

```python
raise ToolError(
    "transient",                                       # the category
    "The policy system didn't respond.",               # what went wrong
    retryable=True,                                    # could the same call work later?
    hint="Try once more, then tell the user it's down.",  # what to do instead
)
```

The model receives it with MCP's `isError` flag set, as
`{"errorCategory": ..., "isRetryable": ..., "message": ..., "hint": ...}`.

Paste this into the dev tab:

```
In policy_desk/server.py, add error handling using ToolError from errors.py:

1. Catch backend.Unavailable and backend.NotFound and raise the matching ToolError: Unavailable is transient and retryable, NotFound is validation.
2. A policy number that doesn't exist must be a validation error, not an empty answer. But a search that finds nothing is not an error: it's an empty result. Keep the two apart.

When you're done, tell me which error each tool can now return, and when.
```

The rule: **a raw exception should never reach the model.** If one does,
the model sees only "Error executing tool ..." with no reason, and has to
guess.

**Rerun P4** (quit, reset the data and restart the agent tab first; the
system is still "down"). You should see a `transient` error: Claude
retries once at most, then tells you the system is down and to try
later. Afterwards, bring it back: in the dev tab, `! rm policy_desk/.offline`.

---

## 8. Turn your checklist into a skill (5 min)

You've just applied a set of design rules by hand. Turn them into a skill,
so anyone on the team can check a tool change the same way. Create
`.claude/skills/tool-review/SKILL.md`:

```markdown
---
name: tool-review
description: Review the PolicyDesk tool definitions against our tool design checklist. Use when asked to review or audit the tools.
argument-hint: "[tool name; leave blank for every tool]"
context: fork
allowed-tools: Read, Grep, Glob
---
Review the `@mcp.tool()` functions in `policy_desk/server.py`.
Read `policy_desk/backend.py` too, to see what each tool's code really does.
Only review this tool, if one is given: $ARGUMENTS

For each tool, check:
- Does the name say what it does?
- Does the description say what it does, when to use it instead of a
  similar tool, what it needs, and what it returns (including an empty
  result)?
- Do the type hints make the right arguments required, limit fixed
  values with `Literal`, and describe any argument whose format isn't
  obvious?
- Can a failure reach the model as a bare exception, or come back
  looking like success?

Only report a problem if it would make the model pick the wrong tool,
pass the wrong arguments, or tell the user something untrue. Leave out
nice-to-haves. If a tool has no such problem, leave it out; if none do,
say "No problems found."

Reply with one Markdown table and nothing else: tool, problem, why it
misleads the model, suggested fix. At most 3 rows per tool, worst first.
Don't change any files.
```

Three settings to notice:

- `context: fork` runs the skill in its own subagent. All the reading
  happens there; only the table comes back to your session.
- `allowed-tools: Read, Grep, Glob` makes it read-only. It *can't* edit,
  whatever the prompt says.
- `argument-hint` is what you see when you type `/tool-review` without an
  argument. `$ARGUMENTS` is where the argument goes.

This one has no `disable-model-invocation`, so Claude can start it
itself when you ask for a review.

**Run it** in the dev tab: `/tool-review`. A solid redesign may get "No
problems found." If something is listed, is it worth fixing, or a
judgment call? Try `/tool-review search_policies` to review just one tool.

The rule about what counts as a problem matters: without it, a review
always finds *something*, and a list of nice-to-haves hides the one
finding that matters.

---

## 9. Give each agent only the tools it needs (5 min)

MCP tools show up in Claude Code as `mcp__<server>__<tool>`. Subagent
definitions can list them like any other tool. Create
`.claude/agents/policy-reader.md`, using **your** tool names:

```markdown
---
name: policy-reader
description: Read-only answers about PolicyDesk policies. It can't change anything.
tools: mcp__policydesk__search_policies, mcp__policydesk__get_policy
model: haiku
---
You answer questions about PolicyDesk policies. You can read
but not change anything. If asked to change something, say which tool
that would need and that you don't have it.
```

In the **dev tab**, restart Claude Code (it needs its Agent tool for
this), then ask:

```
Use the policy-reader agent to summarise James Chen's policy, and have it reinstate it.
```

- The reader can't reinstate it: `update_policy_status` isn't in its
  tool list.
- What does the **main** session do next? Limiting a subagent's tools
  doesn't limit the session that started it. To block a tool for the
  session itself, add `"mcp__policydesk__update_policy_status"` to the `deny` list
  in `.claude/settings.json`, the same list that hides the lab
  instructions.

---

## 10. Claude Code without a human: CI (3 min)

In a pipeline nobody can answer a prompt, so Claude Code runs with `-p`:
one prompt in, one answer out. With `--output-format json` and
`--json-schema`, the answer is data a script can act on. Run your team's
checklist the way a CI job would, on every change, in a *fresh* session:

```
claude -p "Review the uncommitted changes to policy_desk/server.py (run git diff) against the checklist in .claude/skills/tool-review/SKILL.md. Report only real problems." \
  --model haiku \
  --output-format json \
  --json-schema "$(cat ci/review-schema.json)" \
  --allowedTools "Bash(git diff*)" Read Grep \
  | python -m json.tool
```

(PowerShell: put it on one line and use
`--json-schema (Get-Content ci/review-schema.json -Raw)`.)

Find `structured_output.findings` in the result. `ci/claude-review.yml`
shows the same command as a GitHub Actions job. Notice:

- `--allowedTools` is the whole permission set. With no human to approve
  anything, whatever isn't allowed is denied.
- A **separate** session reviews the change. The session that wrote it
  shares its assumptions.
- The checklist is the skill you wrote in section 8: one source of truth,
  used by hand and in CI.

---

## 11. Debrief (3 min)

- Which change made the biggest difference: splitting the tools, the
  descriptions, the type hints or the errors? Which prompt showed it?
- What belongs in `CLAUDE.md`, and what belongs in a rule or a
  skill?
- An agent is defined by its tool list. What would you check first in an
  agent definition someone hands you?

**Diagnose-it answer (section 1):** in `~/.claude/CLAUDE.md`, the
user-level file. It applies only to you and isn't in git. Move shared
conventions to the project's `CLAUDE.md` or `.claude/rules/`.

**Practice question 1.** An agent has two tools: `search_customers`
("Searches customers") and `lookup_customer` ("Looks up a customer"). It
often calls the wrong one, and sometimes both. What is the most effective
first fix?

- A. Add few-shot examples to the system prompt showing the right tool
- B. Rewrite both descriptions to say what each takes, what it returns, and
  when to use it instead of the other
- C. Merge them into one tool with a `mode` argument
- D. Switch to a more capable model

<details><summary>Answer</summary>

**B.** The descriptions are the root cause. A treats the symptom and costs
prompt space on every request. C hides two jobs in one tool, which is what
the starter `policy` tool did. D is expensive, and a better model still
can't read intent that isn't written down.
</details>

**Practice question 2.** Your repo has test files in 30 packages. You want
test conventions applied whenever Claude edits a test, without adding them
to every session. What should you do?

- A. Add the conventions to the root `CLAUDE.md`
- B. Add a `CLAUDE.md` to each package's `tests/` folder
- C. Create `.claude/rules/testing.md` with `paths: ["**/tests/**/*"]`
- D. Create a `/test-conventions` skill and ask developers to run it first

<details><summary>Answer</summary>

**C.** A path-scoped rule loads only when matching files are touched,
wherever they are. A loads every session. B means 30 copies to keep in
sync. D depends on people remembering.
</details>

---

## Clean up

The PolicyDesk MCP server isn't needed after this lab, so remove it
(in a real team you'd keep `.mcp.json` committed):

```
claude mcp remove --scope project policydesk
```

Then let Claude save your work, so later labs start clean. In your dev
tab:

```
> Commit everything I changed or added in this lab, with a short message. Don't push.
```

A reference redesign is in `policy_desk/solution/server.py`. Compare
it with yours: there's more than one good answer.

---

## Appendix: if MCP is turned off

The tool design lesson doesn't depend on MCP. Instead of section 4,
install a skill that teaches Claude to run the same tools from a script:

```
mkdir -p .claude/skills/policydesk-tools
cp policy_desk/fallback/SKILL.md .claude/skills/policydesk-tools/SKILL.md
```

Try the script yourself first:

```
python policy_desk/cli.py list
python policy_desk/cli.py call policies '{"q": "PL-1001"}'
```

Then follow Part 2 as written, with one change: start the agent tab
with `claude --tools "Bash,Skill"` instead of `claude --tools ""`, so it
can run the script. Your edits to `server.py` take effect on the next
call, with no restart. Worth noticing:

- With MCP, Claude Code shows the model each tool's schema directly. Here
  the model has to run `cli.py list` and choose to follow it: the skill is
  doing the job MCP's tool list did.
- Every call is a Bash command, so permissions are about which *commands*
  may run, not which *tools*. A read-only subagent (section 9) would need
  rules like `Bash(python policy_desk/cli.py call get_policy *)`. That's
  one of the strongest arguments for MCP: each tool is a separate thing you
  can allow or deny.
