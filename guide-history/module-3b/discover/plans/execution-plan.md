# Execution Plan - Module 3b: Guard and Agent

**Version:** 1.0  
**Date:** 2026-12-19T11:36:36Z

## Overview

Implement two functions: `guard.refusal_for()` to block other-employee queries, and `agent.answer()` as a LangGraph agent that loops between the AI model and tools until it has an answer or reaches the 4-call limit.

## Files to Change

### 1. guard.py
**Current state:** Empty `refusal_for()` stub raising NotImplementedError

**Changes:**
- Use regex to find all staff IDs matching pattern E### (case-insensitive)
- Compare each found ID against asker_id (case-insensitive)
- If any ID doesn't match the asker, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- Otherwise return None

**Why first:** The guard is simpler and has no dependencies. Testing it confirms the pattern matching works before moving to the agent.

### 2. agent.py
**Current state:** Empty `answer()` stub raising NotImplementedError

**Changes:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import TypedDict for state typing
- Define AgentState with: conversation (list), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), reply (str), tool_calls (list)
- Create three functions:
  - `model_node(state)`: calls `call_model()`, appends the Content to conversation, increments ai_calls, adds tokens, appends an ai_step, extracts tool_calls and reply text, returns updated state
  - `tool_node(state)`: for each tool_call, calls `call_tool()`, collects results, appends tool_steps, appends tool_reply() Content to conversation, stores tool results, returns updated state
  - `route_after_model(state)`: returns "tools" if tool_calls exist and ai_calls < 4, otherwise END
- Build StateGraph: add model_node, add tool_node, add edge from START to model, add conditional edge from model using route_after_model, add edge from tool back to model
- Compile the graph
- Initialize state with the user's message as first Content
- Invoke the graph
- Return the final state as dict with reply, steps, ai_calls, tokens, tool_results

**Why second:** The agent depends on understanding the full flow. It's the core deliverable and needs the guard working first so we can test the full handler path.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` covers:
- Guard refuses other employee IDs
- Guard allows asker's own ID or no ID
- Refused messages make no AI or tool calls
- Agent calls tools then answers
- Steps are in order
- Tokens sum correctly
- Agent stops at 4 calls
- Two messages work through the chat route

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all module tests
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all system checks

## What We Will Not Do

- **Conversation memory:** Not in this module (Module 3 full build)
- **Ask clarifying questions:** Not in this module (Module 3 full build)
- **Allow-list for approved pairs:** Not in this module (Module 3 full build)
- **Change handler.py, model_tools.py, mcp_runtime.py, or test files:** They are given and work correctly
- **Add error recovery beyond passing errors to the model:** The model can see tool errors and handle them

## Risks and Mitigations

**Risk:** LangGraph state changes in edge function don't persist  
**Mitigation:** Follow the rule: state changes only in nodes. Edge functions only return the next node name.

**Risk:** Regex pattern misses valid IDs or matches invalid ones  
**Mitigation:** Use pattern `r'\bE\d{3}\b'` with case-insensitive flag and word boundaries to match exactly E followed by 3 digits.

**Risk:** Agent loops forever if routing logic is wrong  
**Mitigation:** Test the 4-call limit explicitly with a fake model that never stops requesting tools.

## Estimated Effort

- Guard implementation: 15 minutes (simple regex and dict return)
- Agent implementation: 45 minutes (LangGraph setup, state management, three functions)
- Testing and debugging: 30 minutes
- **Total:** ~90 minutes
