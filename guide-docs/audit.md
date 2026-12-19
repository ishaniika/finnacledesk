# Module 3a Audit Trail

## Start, 2026-12-19T10:45:54Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-docs structure, read existing code (server.py, mcp_runtime.py, test file, data files), understood the pattern to follow from search_handbook tool.

**Decision:** Starting module 3a fresh. Ready to move to Requirements stage.


## Requirements, 2026-12-19T10:50:40Z
**Student said:** "PROCCED"
**Done:** Using recommended answers for all verification questions (empty list for no claims, YYYY-MM-DD date format, sort by submitted_on, return partial data for malformed rows, amounts as integers).
**Decision:** Proceeding to write requirements.md with approved assumptions.


## Requirements Approval, 2026-12-19T10:51:47Z
**Student said:** "PROCEED"
**Done:** Requirements approved with all 4 checklist items passing.
**Decision:** Moving to Execution Plan stage.


## Execution Plan Approval, 2026-12-19T10:52:52Z
**Student said:** "proceed"
**Done:** Execution plan approved with all 2 checklist items passing.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan Approval, 2026-12-19T10:54:05Z
**Student said:** "proceed"
**Done:** Code generation plan approved with all 5 checklist items passing.
**Decision:** Moving to Code and Test Run stage. Will implement all 10 steps and tick checkboxes as each is completed.


## Code and Test Run, 2026-12-19T10:58:03Z
**Student said:** "proceed"
**Done:** Implemented all 10 steps of the code generation plan. Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py` with imports (csv, Path), empty Pydantic input model, tool function with comprehensive docstring, asker validation from meta, CSV loading/filtering/sorting, and JSON return. All tests pass: pytest (7 passed in 18.01s), tools_check for E017 (only EXP-0033), tools_check for E012 (EXP-0031, EXP-0027 newest first), check.py (8/8 passed).
**Decision:** Code and Test Run complete with all 4 checklist items passing.

## Finish, 2026-12-19T10:58:03Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3a: the claims tool\"."
**Done:** Updated guide-state.md to Finish stage and completed audit.md entries. Ready to stage files and check for keys.
**Decision:** Proceeding with git operations for final commit.
