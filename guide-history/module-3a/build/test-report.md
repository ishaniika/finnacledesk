# Module 3a: Test Report

## Implementation Summary

Added the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. The tool:
- Reads the asker's identity from `ctx.request_context.meta.asker_id` (system-provided, never from the AI model)
- Has zero input parameters (enforced by empty Pydantic model)
- Loads `data/expense_claims.csv` and filters to only the asker's claims
- Sorts by `submitted_on` descending (newest first)
- Returns all 8 fields as JSON, with dates in YYYY-MM-DD format and amounts as integers

## Test Results

### 1. Module Tests: `uv run pytest tests/test_module3a.py`

```
.......                                                        [100%]
7 passed in 18.01s
```

**Result**: ✓ PASS - All 7 tests passed

### 2. E017 Claims Check: `uv run tools_check.py --as E017`

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Result**: ✓ PASS - Shows only EXP-0033 (E017's claim), no other employee's claims

### 3. E012 Claims Check: `uv run tools_check.py --as E012`

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Result**: ✓ PASS - Shows only E012's claims (EXP-0031, EXP-0027), correctly sorted newest first

### 4. Project Checks: `uv run check.py`

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result**: ✓ PASS - Every line passed

## Security Verification

The three-layer security guardrail is verified:

1. **No input parameters**: The test `test_the_tool_takes_no_inputs` confirmed the tool's input schema has no properties
2. **Asker from system**: The test `test_a_call_with_no_asker_is_refused` confirmed calls without `asker_id` in meta are rejected
3. **Filter by asker**: Tests `test_an_employee_sees_only_their_own_claims` and tools_check commands confirmed employees see only their own claims

## Conclusion

All success criteria met. The `get_my_expense_claims` tool is working correctly and enforces the critical security requirement: employees can only see their own expense claims, never another employee's claims.
