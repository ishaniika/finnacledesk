# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What**: Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes**:
- Import the `csv` module to read `data/expense_claims.csv`
- Import `Path` from `pathlib` to construct the CSV file path
- Create an empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
- Define the `@mcp.tool()` function `get_my_expense_claims` with:
  - Context parameter to read the asker from `ctx.request_context.meta`
  - Logic to read and parse the CSV file
  - Filter claims by `employee_id == asker_id`
  - Sort by `submitted_on` descending (newest first)
  - Return as JSON string
- Add error handling for missing asker

**Why this file**: This is the MCP server where all tools are defined. The existing `search_handbook` tool shows the exact pattern to follow.

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
All 7 tests must pass:
- `test_the_tool_exists`: verifies the tool is registered with MCP
- `test_an_employee_sees_only_their_own_claims`: verifies E017 sees only EXP-0033
- `test_claims_come_newest_first`: verifies E012's claims are sorted correctly
- `test_each_claim_has_the_described_fields`: verifies all 8 fields present and date format
- `test_the_tool_takes_no_inputs`: verifies empty input schema
- `test_a_call_with_no_asker_is_refused`: verifies error when no asker in meta
- `test_an_unknown_employee_gets_no_claims`: verifies empty list for E999

### 2. `uv run tools_check.py --as E017`
Must print only claim EXP-0033 (E017's single claim).

### 3. `uv run tools_check.py --as E012`
Must print claims EXP-0031 and EXP-0027 (E012's two claims, newest first).

### 4. `uv run check.py`
Must pass every line (linting, type checking, or whatever project-specific checks this runs).

## What We Will Not Do

- **Not changing** `mcp_runtime.py` - it already handles passing `asker_id` in `_meta`
- **Not changing** `tests/test_module3a.py` - locked test file
- **Not changing** `data/expense_claims.csv` - given data
- **Not creating** a database or complex data layer - reading CSV directly is sufficient
- **Not adding** claim filtering, search, or aggregation features - that's for the agent (module 3b)
- **Not adding** authentication logic - the desk handles that before calling tools
- **Not creating** an employee lookup or validation layer - the tool simply filters the CSV

## Implementation Order

1. Add imports (`csv`, `Path`)
2. Create empty Pydantic input model
3. Define the tool function with proper docstring for the AI model
4. Read asker from context with error handling
5. Load and parse CSV file
6. Filter claims by employee_id
7. Sort by submitted_on descending
8. Return as JSON
9. Run all tests and verify success criteria
