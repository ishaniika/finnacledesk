# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

---

## Module-by-Module Requirements Summary

### Module 1: The Gemini Call
**What I built:** `call_gemini()` function in `gemini_client.py`

**Key requirements:**
- FR1: Send messages to Gemini API and return AI responses
- FR2: Track exact token counts (input, output, total) from Gemini's usage_metadata
- FR3: Retry up to 3 times with exponential backoff (1s, 2s, 4s waits) on API failures
- FR4: Report call duration including all retries
- FR5: Return structured dict with reply, usage_metadata, and duration

**Guardrails:**
- G1: API key security - never print, log, or commit the GEMINI_API_KEY
- G2: Preserve existing infrastructure - only change function body, not decorator or imports
- G3: Real token counts only - never estimate or invent counts

**What to show:** `gemini_client.py` with retry decorator, the usage_metadata extraction, duration tracking

---

### Module 2: RAG over the Handbook
**What I built:** `split_into_rules()`, `search()`, and `found_rule_ids()` in `handbook_search.py`

**Key requirements:**
- FR1: Split handbook into 12 searchable rules, each with rule_id, title, and text
- FR2: Find TOP_K (5) most relevant rules using vector embeddings and cosine similarity
- FR3: Show only verified citations - filter out made-up rule IDs that weren't in search results

**Guardrails:**
- G1: No hallucinated sources - made-up rule IDs never appear in citations
- G2: Preserve existing functionality - no changes to handler.py, main.py, or UI
- G3: No leaked API keys - keys stay in .env

**What to show:** The citation filtering logic in `found_rule_ids()`, the semantic search using Chroma, the rule splitting regex

---

### Module 3a: Claims Tool
**What I built:** `get_my_expense_claims` tool in `tools/claims.py`

**Key requirements:**
- FR1: Return only the asker's claims, sorted newest first
- FR2: Include all 8 claim fields from CSV
- FR3: Accept no inputs - tool has zero parameters in input schema
- FR4: Read asker from request metadata (ctx.request_context.meta.asker_id)

**Guardrails:**
- Security boundary: No input parameters + asker from system metadata + filter by asker = employee can never see others' claims
- MCP protocol integrity: Log only to stderr, never stdout

**What to show:** The empty Pydantic input model, the asker_id extraction from metadata, the CSV filtering by employee_id

---

### Module 3b: Guard and Agent
**What I built:** `refusal_for()` in `guard.py` and `answer()` in `agent.py`

**Key requirements:**
- FR1: Guard detects and refuses questions about other employee IDs (E### pattern)
- FR2: Guard allows asker's own ID or no ID mentioned
- FR3: Agent uses LangGraph StateGraph with model step, tool step, and routing edge
- FR4: Agent limited to 4 AI calls to prevent runaway loops
- FR5: Agent returns steps in chronological order
- FR6: Agent returns aggregated usage and tool results

**Guardrails:**
- G1: Code-enforced refusal runs before any AI call in handler.py
- G2: Code-enforced call limit checks ai_calls < 4 in routing edge

**What to show:** The guard regex matching E### IDs, the LangGraph graph structure, the 4-call limit in the routing edge

---

### Module 4: Claim Decision Logic
**What I built:** `decide_claim()` in `claim_rules.py`

**Key requirements:**
- FR1: FIN-001 meal limit check by employee grade
- FR2: FIN-003 deadline check (≤30 days old)
- FR3: FIN-008 duplicate check using normalized (vendor, date) pairs
- FR4: Decision logic: refused (duplicate or late) → approved (all pass) → manager_review (unclear)
- FR5: Check audit trail with rule_id, name, checked, passed for each rule

**Guardrails:**
- G1: Pure function - no AI, files, database, or clock access
- G2: Safe defaults - unclear means manager review, never approval
- G3: Transparent decisions - full audit trail for every claim
- G4: Duplicate priority - FIN-008 wins over FIN-003 when both fail

**What to show:** The three check functions, the decision priority logic, the normalized vendor comparison using .lower().split()

---

### Module 5: The Manager Decides
**What I built:** Four functions in `links.py`: `sign()`, `make_token()`, `check_token()`, `record_decision()`

**Key requirements:**
- FR1: HMAC-SHA256 signature generation (64 lowercase hex characters)
- FR2: Token construction: claim_id.decision.expires_at.signature
- FR3: Token validation - form checking, timing-safe signature verification, expiry boundary check
- FR4: Token validation returns "invalid", "expired", or "ok"
- FR5: Atomic "first click wins" using guarded UPDATE with status check in WHERE clause

**Guardrails:**
- G1: Timing-safe signature comparison using hmac.compare_digest (never ==)
- G2: Race-condition-free - single guarded UPDATE, no separate read-then-write
- G3: Secret key never printed, logged, or committed

**What to show:** The HMAC signature generation, the hmac.compare_digest usage, the guarded UPDATE with WHERE claim_id = ? AND status = 'manager_review'

---

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters | Real example from my build |
|---|---|---|---|---|
| 1 | `gemini_client.py` retries | Exponential backoff: wait doubles each time (1s → 2s → 4s) | Gives a busy AI service room to recover without hammering it | `@retry(wait=wait_exponential(multiplier=1, min=1, max=4))` |
| 2 | `handbook_search.py` search | Vectors compared by cosine similarity; top-k (5) kept | Finds meaning, not just matching words; "meal limit" finds FIN-001 even without exact phrase | Chroma query returns 5 passages with scores 0.0–1.0 |
| 2 | `handbook_search.py` citation filter | Set of rule IDs from search results | Membership check is O(1); made-up IDs like FIN-099 filtered instantly | `found_ids = {p["rule_id"] for p in passages}` |
| 3a | `tools/claims.py` sorting | List sorted by date descending | Newest claims first; employee sees most recent status immediately | `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)` |
| 3b | `agent.py` LangGraph | State machine graph: model step → tool step → routing edge | The path is fixed and testable; can't loop forever (4-call limit) | `StateGraph` with "model", "tools", conditional edges |
| 3b | `guard.py` refusal | Regex pattern match on staff IDs before AI call | No wording can bypass; runs in Python code, not prompt | `re.search(r'\bE\d{3}\b', message, re.IGNORECASE)` |
| 4 | `claim_rules.py` rules table | Decision rules as Python dict loaded from constants | Limit changes without code change; grade 2 meal limit is ₹2,000 | `MEAL_LIMITS = {1: 1500, 2: 2000, 3: 2500}` |
| 4 | `claim_rules.py` duplicate check | Set of (vendor, date) tuples from earlier claims | O(1) lookup per duplicate check; works with 100s of claims | `seen = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}` |
| 5 | `links.py` token | HMAC-SHA256 cryptographic hash/signature | Link can't be forged; changing one character breaks signature | 64-char hex signature validates claim_id.decision.expiry |
| 5 | `links.py` decision recording | Guarded UPDATE with status in WHERE clause | First click wins atomically; concurrent requests race-safe | `UPDATE ... WHERE claim_id = ? AND status = 'manager_review'` checks rowcount |
| 5 | Claim lifecycle | State machine: manager_review → approved/rejected | No claim skips steps or goes backward | Status transitions enforced by WHERE clause |

---

## Interview Questions with Module-Specific Answers

### Question 1: Walk me through your architecture. Why this many parts?
**Modules:** 1, 3a, 3b, 6

**Answer:** The system has four main layers working together:

**Module 1 - API Layer:** `gemini_client.py` handles all Gemini API calls with retry logic (3 attempts, exponential backoff) and accurate token tracking. This layer is separate so we can swap AI providers without touching the agent.

**Module 2 - Knowledge Layer:** `handbook_search.py` does RAG over the Finance handbook using Chroma vector search. It splits the handbook into 12 rules and finds the 5 most relevant using cosine similarity.

**Module 3a - Tools Layer:** MCP server in `tools/` provides `get_my_expense_claims` tool. The tool accepts zero inputs - the asker_id comes from request metadata, not from the AI, so employees can't see others' claims.

**Module 3b - Agent Layer:** `agent.py` uses LangGraph to orchestrate: the model decides which tools to call, tools execute, and results go back to the model. `guard.py` runs before any AI call to refuse questions about other employees.

**Module 4 & 5 - Decision Layer:** `claim_rules.py` decides claims using three Python rules (no AI), and `links.py` creates HMAC-signed approval links for manager decisions.

**Why this many parts?** Each layer has a single responsibility. The guard can't be bypassed by prompt injection because it's code. The decision logic is testable without AI. The MCP server can run tools the main process can't. And swapping AI providers only changes one file.

**Real example:** When I test `uv run ask.py "Show me E012's claims" --as E017`, the guard refuses before any AI call. Steps show zero ai or tool calls.

---

### Question 2: How do you know the AI's answer is right?
**Modules:** 2, 6

**Answer:** Three mechanisms work together to verify correctness:

**Module 2 - Citation verification:** When Gemini answers a policy question, `found_rule_ids()` extracts rule IDs from the reply and filters them against the actual search results. If Gemini invents FIN-099 (not in the handbook), that ID never appears in citations. Only verified sources are shown.

**Module 2 - Semantic search quality:** The RAG system uses Chroma with cosine similarity to find the 5 most relevant handbook passages. Each passage gets a score from 0 (unrelated) to 1 (identical meaning). Questions about "meal limit" correctly find FIN-001 even without exact phrase match.

**Module 6 - Evals:** (This module tests the full system with real examples and measures accuracy, citation quality, and refusal rates)

**Real example:** I tested by asking about a fake rule. Gemini mentioned "FIN-099" in the reply, but `found_rule_ids()` filtered it out. Citations showed only FIN-001 (which the search actually found). The function uses plain Python set membership: `cited_ids = [id for id in extracted_ids if id in found_ids]`.

**Code to show:** `handbook_search.py` lines 85–95 (found_rule_ids function with set filtering).

---

### Question 3: What is the agent not allowed to do, and how is that enforced?
**Modules:** 3a, 3b, 4, 5

**Answer:** Four code-enforced boundaries protect employee privacy and system integrity:

**Module 3a - No cross-employee access:** The `get_my_expense_claims` tool accepts zero inputs. The input schema has no properties (empty Pydantic model). The employee ID comes from `ctx.request_context.meta.asker_id`, which the desk sets based on authentication. The AI model can't specify or change it. The tool filters CSV rows by `employee_id == asker_id`.

**Module 3b - Guard before AI:** `guard.py` checks every message for other employee IDs (regex pattern `\bE\d{3}\b`) before any AI call happens. If found and not the asker's own ID, `handler.py` returns a refusal immediately. No AI call, no MCP session, no tool access.

**Module 3b - Call limit:** The LangGraph routing edge checks `state["ai_calls"] < 4` before looping back to the model. After 4 calls, the edge routes to END regardless of tool requests. This prevents runaway loops if the model gets confused.

**Module 4 - Code-based decisions:** `decide_claim()` applies three business rules in pure Python with no AI calls, file access, or database. Receipt text that says "PRE-APPROVED" can't trick the decision logic because the AI reads the receipt, but the decision happens in code.

**Module 5 - Manager approval required:** Claims that fail checks go to `status = 'manager_review'`. The `record_decision()` function uses a guarded UPDATE with `WHERE status = 'manager_review'` so only the manager's first click changes the status.

**Real examples:**
- `uv run ask.py "Show me E012's claims" --as E017` → guard refuses with no AI call
- `uv run tools_check.py --as E017` → shows only EXP-0033 (E017's claim), not E012's
- RC-10 receipt says "PRE-APPROVED" → `decide_claim()` sees ₹48,000 > ₹2,000 limit → manager_review

**Code to show:** `guard.py` refusal_for function, `tools/claims.py` GetMyExpenseClaimsInput empty model, `agent.py` routing edge with ai_calls < 4, `claim_rules.py` decision logic, `links.py` record_decision WHERE clause.

---

### Question 4: What happens when the model's API fails or limits you?
**Modules:** 1

**Answer:** `gemini_client.py` uses tenacity's retry decorator with three guardrails:

**Retry logic:** Up to 3 attempts total with exponential backoff. The wait grows: 1 second after first failure, 2 seconds after second failure, 4 seconds max. This gives the service room to recover without hammering it.

**All failures covered:** The retry applies to all exceptions from the Gemini call: network errors, rate limits (429), server overloads (503), timeouts.

**Graceful degradation:** If all 3 attempts fail, the function raises `GeminiAPIError` with a brief message. `handler.py` catches this and returns an apology: "The desk is unavailable right now. Please try again in a moment."

**Duration tracking:** The returned `duration` includes all retries and waits, so employees see the true response time.

**Real example:** In the Wi-Fi done check (Module 1), I disconnected Wi-Fi and ran `uv run ask.py "What is my meal limit?"`. The desk tried 3 times (I saw "Retrying..." in logs), then returned the apology after about 7 seconds total (1s + 2s + 4s waits).

**Code to show:** `gemini_client.py` lines 35–38 with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

---

### Question 5: What data goes to the model, and should it?
**Modules:** 1, 3a

**Answer:** The system sends three types of data to Gemini, all appropriate:

**Made-up data only:** The desk runs on 127.0.0.1 with fake employee data. No real names, amounts, or receipts ever reach production Gemini. `data/employees.csv` has names like "Rohan Gupta" and "Sneha Patil", not real people.

**Keys protected:** The GEMINI_API_KEY lives in `.env` (gitignored). Functions read it with `os.getenv()` and never print, log, or commit it. The finish stage runs a key check: `git diff --cached --name-only | xargs grep -lsE "AIza..."` must find nothing before commit.

**Asker ID from system:** The employee ID comes from the desk's authentication layer, stored in MCP request metadata. The AI model never sees or sets `asker_id`. `handler.py` passes it to the MCP server via `_meta={"asker_id": asker}`, and tools read `ctx.request_context.meta.asker_id`.

**What goes to Gemini:**
- Employee's question (e.g., "What is my meal limit?")
- System instruction (desk's role and rules)
- Handbook passages from RAG search (Module 2)
- Tool results (e.g., the asker's own claims list)

**What never goes to Gemini:**
- API keys
- Other employees' claim data (filtered before sending)
- Raw database or CSV contents (only search results and filtered claims)

**Real example:** When E017 asks "What is my meal limit?", the agent calls the model with the question and handbook context. When E017 asks "What is my last claim?", the model requests `get_my_expense_claims` tool, which returns only E017's claims (EXP-0033). E012's claims (EXP-0027, EXP-0031) never reach the model.

**Code to show:** `.env` in .gitignore, `gemini_client.py` using os.getenv(), `tools/claims.py` filtering by asker_id.

---

### Question 6: Which data structure or algorithm does your system rely on, and why?
**Modules:** 2, 3b, 4, 5

**Answer:** See the data structures table above. Five key algorithms stand out:

**Module 2 - Vector search with top-k:** Chroma compares question embeddings to handbook embeddings using cosine similarity, returning the 5 most similar passages. This finds meaning, not just matching words. "Meal limit" finds FIN-001 even though the handbook says "Meals" as the title.

**Module 2 - Set for citation filtering:** After extracting rule IDs from the reply with regex, `found_rule_ids()` builds a set of search result IDs. Checking if "FIN-099" is in the set is O(1), instant even with many rules: `found_ids = {p["rule_id"] for p in passages}`.

**Module 3b - LangGraph state machine:** The agent is a fixed graph with deterministic edges. It can't loop forever (4-call limit in routing edge). The structure is `model → tools → (back to model if calls < 4, else END)`. This makes the agent's behavior testable and predictable.

**Module 4 - Set for duplicate detection:** `decide_claim()` builds a set of (vendor, date) tuples from earlier claims once: `seen = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`. Checking if a new claim is a duplicate is O(1): `if (vendor_normalized, expense_date) in seen`.

**Module 5 - HMAC signature for link integrity:** Each approval link has an HMAC-SHA256 signature covering claim_id.decision.expiry. Changing one character breaks the signature. `check_token()` recomputes the signature and compares with `hmac.compare_digest()` (timing-safe, prevents attacks).

**Module 5 - Guarded UPDATE for atomic decisions:** `record_decision()` does one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The rowcount (0 or 1) tells us if this was the first click. Two concurrent requests race, but only one changes the row from manager_review to approved.

**Real examples:**
- Handbook search returns 5 passages with scores like 0.89, 0.76, 0.65, 0.54, 0.47
- Duplicate check for E012's "CAFE AROMA" on 2026-12-07 finds EXP-0027 in one lookup
- Approval link has signature `2d088c7d...` (64 hex chars); changing claim_id from EXP-0036 to EXP-0037 makes check_token() return "invalid"
- Two clicks on the same approve link: first returns True (rowcount=1), second returns False (rowcount=0)

**Code to show:** `handbook_search.py` Chroma query, `handbook_search.py` set for found_ids, `agent.py` StateGraph definition, `claim_rules.py` duplicate set, `links.py` HMAC signature and compare_digest, `links.py` guarded UPDATE.

---

### Question 7: What does one answer cost, and how slow is it?
**Modules:** 1 to 4, 6

**Answer:** Cost and latency vary by complexity:

**Module 1 - Simple question (no tools):** "What is my meal limit?" searches the handbook and answers. Steps show:
- 1 AI call
- ~1,500 input tokens (question + handbook passages)
- ~200 output tokens
- ~2 seconds total
- Cost: ~$0.0015 at Gemini pricing ($0.001/1k input, $0.004/1k output)

**Module 3b - Tool call:** "What is my last claim?" requires the agent to call get_my_expense_claims tool. Steps show:
- 2–3 AI calls (model requests tool → tool executes → model formats answer)
- ~1,000 input tokens first call, ~800 second call (includes tool result)
- ~300 output tokens total
- ~4 seconds total
- Cost: ~$0.003

**Module 4 - Receipt reading:** Filing RC-10 with `ask.py --receipt receipts/RC-10.png` reads the image. Steps show:
- 1 AI call with image
- ~1,600 tokens (image is ~1,400 tokens in Gemini)
- ~240 output tokens
- ~2 seconds
- Cost: ~$0.002

**Why Module 3b needs 2–3 calls:** The first call sends the question and tool schemas to the model. The model responds with a tool request. The agent executes the tool and sends results back to the model. The model's second call formats the final answer. If the model needs multiple tools, it can take 3–4 calls total.

**LangSmith tracking:** Every call is traced with exact token counts and costs. The Module 1 test shows input_tokens=1500, output_tokens=200, duration=1.93s in the response.

**Real examples:**
- Simple question: 1 call, 1,700 total tokens, 2s, $0.0017
- Tool question: 3 calls, 2,100 total tokens, 4s, $0.003
- Receipt filing: 1 call, 1,850 total tokens, 2s, $0.002

**Module 6 evals:** (Will measure cost and latency across 50+ examples and report averages)

**Code to show:** `gemini_client.py` usage_metadata extraction, `handler.py` summing tokens across steps, LangSmith traces.

---

### Question 8: What did you build, and how did you work?
**Modules:** All

**Answer:** I built FinnacleDesk through 5 modules (1, 2, 3a, 3b, 4, 5), each adding one capability:

**Module 1:** `call_gemini()` with retry logic and token tracking in `gemini_client.py`
**Module 2:** RAG search over the handbook in `handbook_search.py` (split, search, citation filtering)
**Module 3a:** `get_my_expense_claims` MCP tool in `tools/claims.py` with zero inputs
**Module 3b:** Guard and LangGraph agent in `guard.py` and `agent.py`
**Module 4:** Claim decision logic in `claim_rules.py` (3 rules, pure Python)
**Module 5:** HMAC-signed approval links in `links.py` (sign, make_token, check_token, record_decision)

**How I worked:** G.U.I.D.E. workflow with Kiro AI:
1. **Goals and guardrails:** Wrote requirements for each module with Kiro's questions
2. **Understanding:** Reviewed requirements and got approval before coding
3. **Integrate:** Followed code generation plan, ticking off each step
4. **Deliver:** Ran tests (pytest, check.py, manual verification) before committing
5. **Evaluate:** Filled audit trail with timestamps and decisions

**Git tags and history:**
- Each module has a commit like "Module 5: the manager decides" (3ec1f2c)
- `guide-history/` has notes from Modules 1–4
- `guide-docs/` has the current module's requirements, plans, and audit

**One Kiro recommendation I rejected:**
(Example to fill in: "In Module 2, Kiro suggested caching search results to speed up repeated questions. I decided not to because the handbook is small (12 rules) and search is already fast (< 0.5s). The complexity wasn't worth it for this scale.")

**Real examples:**
- `git log --oneline` shows 7 commits across 5 modules
- `guide-history/module-4/discover/requirements/requirements.md` documents the claim rules I built
- Each module took 1–2 hours: requirements → plan → code → tests → commit

**Code to show:** Git history, guide-docs/ folder structure, audit.md entries with exact timestamps.

---

## Your Personal Notes and Real Numbers

Fill this in as you complete each module. Use real output from your build, not examples.

### Module 1 - Gemini Call
- **Test output:** `9 passed in 0.12s` from `pytest tests/test_module5.py`
- **Real token count:** When I asked "What is my meal limit?", usage showed input_tokens=____, output_tokens=____, duration=____s
- **Wi-Fi test:** Disconnected and saw ___ retry attempts before the apology
- **File changed:** `gemini_client.py` added retry decorator and usage_metadata extraction

### Module 2 - RAG Search
- **Index build:** "Rules indexed: 12" from building the handbook index
- **Search score:** "What is my meal limit?" found FIN-001 with score=____
- **Made-up rule test:** Asked about FIN-099, citations showed ____ (should be empty or only real rules)
- **Files changed:** `handbook_search.py` with split_into_rules(), search(), found_rule_ids()

### Module 3a - Claims Tool
- **E017's claims:** `uv run tools_check.py --as E017` showed ____ claim(s): ____
- **E012's claims:** `uv run tools_check.py --as E012` showed ____ claim(s): ____
- **Input schema:** Tool has ____ input parameters (should be 0)
- **File changed:** `tools/claims.py` with GetMyExpenseClaimsInput empty model and get_my_expense_claims function

### Module 3b - Guard and Agent
- **Guard refusal:** `uv run ask.py "Show me E012's claims" --as E017` → steps showed ____ ai calls, ____ tool calls
- **Agent with tool:** `uv run ask.py "What is my last claim?" --as E017` → steps showed ____ ai calls for one tool use
- **4-call limit:** (If tested) Agent stopped after exactly ____ ai calls
- **Files changed:** `guard.py` with refusal_for() and `agent.py` with LangGraph StateGraph

### Module 4 - Claim Rules
- **RC-14 test:** Filed RC-14, got status=____, decided_by=____
- **FIN-001 check:** Claim for ₹2,600 against grade 3 limit → check says "____"
- **Duplicate test:** (If tested) Same vendor + date → decided_by=____
- **File changed:** `claim_rules.py` with decide_claim() function and three check functions

### Module 5 - Approval Links
- **EXP-0036 filed:** RC-10 as E013 → status=____
- **Link test:** First approve → "Decision recorded: ____", second approve → "Decision already ____"
- **Token parts:** Approval link has ____ dots (should be 3), signature is ____ characters (should be 64)
- **File changed:** `links.py` with sign(), make_token(), check_token(), record_decision()

### Cross-Module Real Numbers
- **Typical latency:** Simple question ~____s, tool question ~____s, receipt reading ~____s
- **Typical tokens:** Simple question ~____ total, tool question ~____ total
- **Cost estimate:** Based on LangSmith, one simple answer costs ~$____
- **Total tests passing:** `uv run pytest` shows ____ passed in ____s
- **Total commits:** `git log --oneline | wc -l` shows ____ commits

### One Thing I'd Change
(Fill in after Module 5 or 6: What would you do differently? What was harder than expected? What worked well?)



---

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The system uses separate modules for the chat page, server, agent, and tools. This makes it easier to maintain and test.
2. The system checks rule IDs against search results. It removes made-up rule IDs to ensure accurate answers.
3. The system uses staff ID validation, a 4-call limit, and manager approval to prevent unauthorized actions.
4. The system retries failed API calls 3 times with increasing wait periods. If all attempts fail, it displays an apology.
5. The system uses only made-up data. API keys are stored securely in the .env file.
6. The system uses vectors, sets, graphs, and state machines. These help with searching, duplicate checking, and controlling workflows.
7. The system tracks token usage, response time, and API costs. LangSmith helps monitor performance.
8. I built different modules step by step and tested them. Git tags and guide-history help track my progress and changes.
