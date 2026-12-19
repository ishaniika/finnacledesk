# Module 3a: Requirements

## Goal
Add a `get_my_expense_claims` tool to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. This is the desk's first tool for private employee data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker, sorted by `submitted_on` date descending (newest first). If the asker has no claims, return an empty list `[]`.

**Test**: `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's two claims come in order EXP-0031, EXP-0027. `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

### FR2: Include all claim fields
Each claim in the JSON list must include all 8 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are formatted as YYYY-MM-DD strings. Amounts are integers (rupees without decimals).

**Test**: `test_each_claim_has_the_described_fields` verifies all 8 fields exist and `expense_date` is "2026-12-07" format.

### FR3: Accept no inputs
The tool accepts zero arguments. The input schema has no properties, enforced by a Pydantic model with no fields. The AI model cannot specify an employee ID.

**Test**: `test_the_tool_takes_no_inputs` verifies the tool's `inputSchema` has no properties.

### FR4: Read asker from request metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None` or missing, the tool raises an error stating the asker is missing.

**Test**: `test_a_call_with_no_asker_is_refused` verifies a call with no `_meta` returns `isError=True` with a message containing "asker".

## Guardrails

**Security boundary**: An employee must never see another employee's claims, regardless of how the AI model phrases the request. This guardrail is enforced by three mechanisms working together:

1. **No input parameters**: The tool's Pydantic input model accepts zero fields, so the AI model has no way to specify an employee ID in the tool arguments.

2. **Asker from system only**: The `asker_id` comes from `ctx.request_context.meta`, which `mcp_runtime.py` sets from the desk's authentication. The AI model never sees or sets this value.

3. **Filter by asker**: The tool filters `data/expense_claims.csv` to return only rows where `employee_id == asker_id`. No other employee's data leaves the tool.

**MCP protocol integrity**: The tool logs only to standard error. Any output to standard output breaks the MCP connection between the desk and server.

**Test coverage**: The locked tests in `tests/test_module3a.py` verify each guardrail: no inputs, asker required, filtering by asker. The module is done when `uv run pytest tests/test_module3a.py` passes, `uv run tools_check.py --as E017` shows only EXP-0033, `uv run tools_check.py --as E012` shows only E012's claims, and `uv run check.py` passes every line.

## Non-Requirements
- No authentication or authorization logic (the desk handles that before calling the tool)
- No claim creation, update, or deletion (read-only access)
- No aggregation, filtering, or search within claims (future agent features)
- No database; read directly from CSV
