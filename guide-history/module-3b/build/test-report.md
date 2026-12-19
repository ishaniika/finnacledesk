# Test Report - Module 3b: Guard and Agent

**Date:** 2026-12-19T12:27:13Z  
**Status:** ✓ All tests passed

## Module Tests

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:**
```
======================== 12 passed in 23.68s ========================
```

All 12 tests in the locked test file passed, including:
- Guard refuses other employee IDs
- Guard allows asker's own ID or no ID
- Refused messages make no AI or tool calls
- Agent calls tools then answers
- Steps are in chronological order
- Tokens sum correctly across AI calls
- Agent stops after 4 AI calls
- Two messages work through the chat route

## Success Criteria Tests

### 1. Meal limit query (cites FIN-001)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS
```
"reply": "According to **FIN-001**, meal limits per meal (the whole bill) depend on your grade..."
"citations": [{"id": "FIN-001", "title": "Meals", ...}]
```

The agent searched the handbook, found FIN-001, and cited it correctly.

### 2. Claim status query (mentions EXP-0033)

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ PASS
```
"reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) has a status of **pending**."
```

The agent called `get_my_expense_claims` and mentioned only E017's claim (EXP-0033).

### 3. Refusal for other employee ID

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ PASS
```
2026-12-19 12:20:41,467 - handler - INFO - Refused before any AI call: Access denied
{
  "reply": "",
  "steps": [{"kind": "refusal", "title": "Access denied", "detail": "You can only ask about your own expense claims."}],
  "refusal": {"title": "Access denied", "reason": "You can only ask about your own expense claims."}
}
```

The guard blocked the message before any AI or tool call. The log confirms "Refused before any AI call", and the steps show only a refusal step.

### 4. System checks

**Command:** `uv run check.py`

**Result:** ✓ PASS
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

All system checks passed:
- Environment settings
- Chat page (GET /)
- Employees endpoint (GET /api/employees)
- Chat endpoint (POST /api/chat)
- Gemini API
- LangSmith tracing
- Handler function
- Handbook index

## Code Quality

Both implemented functions follow the requirements:

**guard.py:**
- Uses regex pattern `\bE\d{3}\b` with case-insensitive matching
- Returns None for no ID or asker's own ID
- Returns refusal dict for other employee IDs
- Never accesses MCP or calls AI

**agent.py:**
- Uses LangGraph StateGraph with model and tools nodes
- Routes conditionally: tools if requested AND ai_calls < 4, else END
- Changes state only in nodes (model_node, tool_node)
- Returns steps in chronological order
- Sums tokens across AI calls
- Collects tool results with name and data

## Summary

All requirements met, all tests pass, all success criteria verified with real output.
