# Code Generation Plan - Module 3b: Guard and Agent

**Version:** 1.0  
**Date:** 2026-12-19T11:37:54Z

## Implementation Steps

### Part 1: Guard Implementation (guard.py)

- [x] **Step 1.1:** Import `re` module for regex pattern matching
- [x] **Step 1.2:** Define regex pattern `r'\bE\d{3}\b'` to match E followed by exactly 3 digits with word boundaries
- [x] **Step 1.3:** In `refusal_for()`, use `re.findall()` with `re.IGNORECASE` flag to find all staff IDs in the text
- [x] **Step 1.4:** Normalize asker_id to uppercase for comparison
- [x] **Step 1.5:** Loop through found IDs, normalize each to uppercase, check if any differs from asker_id
- [x] **Step 1.6:** If a different ID is found, return dict with title "Access denied" and reason explaining employees can only ask about their own claims
- [x] **Step 1.7:** If no different ID is found (empty list or only asker's ID), return None

### Part 2: Agent Implementation (agent.py)

- [x] **Step 2.1:** Import required modules: `TypedDict` from `typing`, `StateGraph` and `END` from `langgraph.graph`, `types` from `google.genai`
- [x] **Step 2.2:** Import helper functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] **Step 2.3:** Define `AgentState` TypedDict with fields: conversation (list), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_calls (list), tool_results (list), reply (str)
- [x] **Step 2.4:** Implement `model_node(state)` function:
  - [x] Extract conversation from state
  - [x] Call `call_model(conversation, tools)` where tools come from state or are passed in
  - [x] Append returned content to conversation
  - [x] Increment ai_calls by 1
  - [x] Add returned tokens to state's token counters
  - [x] Create ai_step dict and append to steps
  - [x] Extract text and tool_calls from result
  - [x] Update reply with text (only if non-empty)
  - [x] Store tool_calls in state
  - [x] Return updated state
- [x] **Step 2.5:** Implement `tool_node(state)` function:
  - [x] Get tool_calls and session from state (session passed via state)
  - [x] For each tool call, call `call_tool(session, call.name, call.args, asker_id)` with error handling
  - [x] Track timing for each tool call
  - [x] Create tool_step dict for each call and append to steps
  - [x] Store results as `{"name": name, "data": result}` in tool_results
  - [x] Build tool_reply Content from calls and results
  - [x] Append tool_reply to conversation
  - [x] Clear tool_calls from state
  - [x] Return updated state
- [x] **Step 2.6:** Implement `route_after_model(state)` function:
  - [x] Check if tool_calls list is non-empty AND ai_calls < MAX_AI_CALLS (4)
  - [x] If both true, return "tools"
  - [x] Otherwise return END
- [x] **Step 2.7:** Build the StateGraph:
  - [x] Create StateGraph instance with AgentState
  - [x] Add "model" node with model_node function
  - [x] Add "tools" node with tool_node function
  - [x] Set entry point to "model"
  - [x] Add conditional edge from "model" using route_after_model
  - [x] Add edge from "tools" back to "model"
  - [x] Compile the graph
- [x] **Step 2.8:** Implement `answer()` function:
  - [x] Get tools list using `await list_tools(session)`
  - [x] Create initial state with:
    - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - steps: `[]`
    - ai_calls: 0
    - all token counters: 0
    - tool_calls: `[]`
    - tool_results: `[]`
    - reply: `""`
    - session and asker_id and tools for nodes to access
  - [x] Invoke compiled graph with initial state
  - [x] Extract final state
  - [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

### Part 3: Testing and Verification

- [x] **Step 3.1:** Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] **Step 3.2:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] **Step 3.3:** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] **Step 3.4:** Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] **Step 3.5:** Run `uv run check.py` and verify all checks pass

## Key Design Decisions

**State management:** All state updates happen inside node functions (model_node, tool_node). The routing edge function only returns the next node name, never modifies state.

**Token tracking:** Tokens are accumulated in state during model_node, so the final return has the sum across all AI calls.

**Tool results format:** Stored as list of dicts with "name" and "data" keys to match the expected return format.

**Session passing:** The MCP session and asker_id are passed through state so tool_node can access them without global variables.

**4-call enforcement:** The routing edge checks `ai_calls < 4` before returning "tools", ensuring the graph stops after the 4th call even if the model requested more tools.

**Empty reply on limit:** When stopped at 4 calls without a final answer, the reply field stays empty (""), which handler.py converts to a Finance team referral message.
