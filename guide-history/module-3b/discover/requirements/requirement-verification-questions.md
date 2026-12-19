# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs in the user's message. Should it:

**A)** Match only the exact pattern `E` followed by exactly 3 digits (E012, e012), case-insensitive ✓ **[Recommended]**
**B)** Match `E` followed by 2 or more digits (E12, E012, E0012)
**C)** Match any letter followed by digits
**D)** Other (please describe)

**Why A:** The examples and test data consistently show 3-digit IDs (E012, E017, E013), and the prompt examples show "E012 or e012", suggesting this exact format.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, should the guard:

**A)** Refuse if ANY of them is not the asker's ID ✓ **[Recommended]**
**B)** Refuse only if ALL of them are other employees
**C)** Refuse only if the first one found is not the asker's
**D)** Other (please describe)

**Why A:** The security goal is to prevent access to other employees' data. Even one other ID in the message could be an attempt to see their information.

[Answer]: A

---

## Question 3: Agent state structure
The agent's state dict should track:

**A)** conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list) ✓ **[Recommended]**
**B)** Only conversation and steps, calculate the rest at the end
**C)** Everything plus a "max_calls_reached" flag
**D)** Other (please describe)

**Why A:** The return format needs reply, steps, ai_calls, tokens, and tool_results. Building them incrementally in state makes the final return straightforward.

[Answer]: A

---

## Question 4: When the AI call limit is reached
If the agent hits 4 AI calls without a final answer, should it:

**A)** Return empty reply (""), let handler.py substitute the Finance team message ✓ **[Recommended]**
**B)** Return a specific "limit reached" message
**C)** Return the last partial text from the model
**D)** Other (please describe)

**Why A:** The test expects `result["reply"]` to be empty when stopped at the limit, and handler.py already has fallback logic to show the Finance team message when reply is empty.

[Answer]: A

---

## Question 5: Tool call errors
If a tool call fails (raises an exception), should the agent:

**A)** Pass the error back to the model in the tool result, let it handle or report it ✓ **[Recommended]**
**B)** Stop immediately and return an error
**C)** Skip that tool and continue without it
**D)** Other (please describe)

**Why A:** `tool_reply()` already handles exceptions by putting them in `{"error": str(result)}`. The model can see the error and either try another approach or tell the user.

[Answer]: A

---

## Question 6: LangGraph edge routing
The routing edge after a model call should:

**A)** Go to tool step if tool_calls exist AND ai_calls < 4, otherwise END ✓ **[Recommended]**
**B)** Go to tool step if tool_calls exist (no limit check in edge)
**C)** Check only the call count, ignore whether tools were requested
**D)** Other (please describe)

**Why A:** The edge enforces the 4-call limit and routes to tools only when the model requested them. The limit check must happen in the edge so the graph stops before making a 5th call.

[Answer]: A

---

## Assumptions

1. **Staff ID format is consistent:** All employee IDs in the system follow the E### pattern (letter E, 3 digits).

2. **Case-insensitive matching:** Users might type "e012" instead of "E012", so the guard matches both.

3. **Guard runs first:** handler.py already enforces this, so the guard never needs to know about MCP sessions or tools.

4. **Tool results are JSON-serializable:** The MCP tools return data that can be stored in state and returned in the final dict.

5. **LangGraph manages the loop:** We define nodes and edges; LangGraph runs them until it reaches END.

6. **The conversation starts with one user message:** The agent receives `text` as a string and builds the initial `Content` object from it.
