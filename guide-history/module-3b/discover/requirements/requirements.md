# Requirements - Module 3b: Guard and Agent

**Version:** 1.0  
**Date:** 2026-12-19T11:35:36Z

## Goal

Add two code-enforced guardrails to FinnacleDesk: (1) refuse questions about other employees' claims before any AI call, and (2) limit the agent to 4 AI calls per message to prevent runaway loops. Implement a LangGraph agent that decides which tools to call and answers from their results.

## Functional Requirements

### FR1: Guard - Refuse other employee IDs
The guard function detects when a message names a staff ID (format E### like E012, case-insensitive) that is not the asker's own ID. If found, it returns a refusal dict with a title and reason; otherwise it returns None to let the message proceed.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns `{"title": "...", "reason": "..."}` and `guard.refusal_for("What is my meal limit?", "E017")` returns None.

### FR2: Guard - Allow the asker's own ID
When the message mentions only the asker's own ID or no ID at all, the guard returns None and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E017's claims", "E017")` returns None (E017 is asking about themselves).

### FR3: Agent - LangGraph loop
The agent uses a LangGraph StateGraph with a model step (calls Gemini with available tools), a tool step (executes the requested tools), and a routing edge that sends work back to the model after tool calls or ends when the model provides a text answer.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` calls the model, the model requests `get_my_expense_claims`, the agent calls it, the model receives the results and answers.

### FR4: Agent - 4-call limit
The agent stops after 4 AI calls to prevent a confused model from looping indefinitely. If stopped at the limit without a final answer, the reply is an empty string, which handler.py turns into a Finance team referral.

**Test:** With a fake model that never stops requesting tools, the agent makes exactly 4 AI calls and returns `{"reply": "", ...}`.

### FR5: Agent - Return steps in order
The agent returns a list of steps showing what happened, in chronological order: each AI call and each tool call, using `ai_step()` and `tool_step()` from model_tools.py.

**Test:** A message that calls one tool produces steps with kinds `["ai", "tool", "ai"]`.

### FR6: Agent - Return usage and results
The agent sums token counts across all AI calls and collects tool results as `[{"name": tool_name, "data": result}, ...]` for the return dict.

**Test:** Two AI calls with 100 input tokens each return `{"input_tokens": 200, ...}`.

## Guardrails

### G1: Code-enforced refusal (FR1, FR2)
The guard runs in handler.py before any AI call or MCP session is created. If it returns a refusal, handler.py returns immediately with a refusal response. This cannot be bypassed by prompt injection because the guard is code, not a system prompt.

**Enforcement:** handler.py calls `guard.refusal_for()` and checks the return value before calling `agent.answer()`.

### G2: Code-enforced call limit (FR4)
The routing edge checks `state["ai_calls"] < 4` before routing back to the model step. After the 4th call, the edge routes to END regardless of whether the model requested more tools.

**Enforcement:** The edge function returns "tools" only when `state["tool_calls"]` is non-empty AND `state["ai_calls"] < 4`, otherwise returns END.

## Non-Functional Requirements

### NFR1: Use existing helpers
The agent uses `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, and `tool_step()` from model_tools.py. It does not reimplement model calls or tool execution.

### NFR2: State changes in nodes only
LangGraph ignores state changes made in edge functions. All state updates (appending steps, incrementing ai_calls, storing tool results) happen inside node functions, not in the routing edge.

### NFR3: LangGraph version
Use LangGraph 1.2.16 as pinned in pyproject.toml.

## Out of Scope

- Conversation memory across messages (Module 3 full build)
- Asking clarifying questions back to the user (Module 3 full build)
- Allow-list of approved employee pairs (Module 3 full build)
- Changing any file other than guard.py and agent.py

## Success Criteria

1. `uv run pytest tests/test_module3b.py` passes all tests
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call in steps
5. `uv run check.py` passes all checks
