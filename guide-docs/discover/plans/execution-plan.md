# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Changes:**
- Add timing logic (start/end time capture)
- Add retry decorator from tenacity above the function
- Create Gemini client with API key from environment
- Call `generate_content()` with model, contents, and config
- Extract response text (or empty string if none)
- Extract token counts from `usage_metadata`
- Return dict with reply, usage_metadata, and duration
- Wrap retry logic to raise `GeminiAPIError` after 3 failures

**Lines affected:** Only the function body between line 32 (the `@traceable` decorator) and line 50 (the `raise NotImplementedError`).

**What stays unchanged:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class
- The `@traceable` decorator line
- The function signature and docstring

## Tests to Run

### 1. Unit tests: `uv run pytest tests/test_module1.py`
**What it tests:**
- Returns the answer from Gemini
- Returns real token counts (not invented)
- Sends correct model, message, and system instruction
- Reports call duration
- Retries on failure
- Gives up after 3 attempts

**Expected:** All tests pass except the `@pytest.mark.live` test which is skipped (needs real API key with RUN_LIVE=1).

### 2. CLI test: `uv run ask.py "What is FinnacleDesk?" --as E012`
**What it tests:**
- End-to-end flow from CLI through handler to Gemini and back
- Real API call with actual token counts

**Expected:** JSON response with reply text and usage showing non-zero token counts.

### 3. Full validation: `uv run check.py`
**What it tests:**
- Environment settings loaded
- Chat page serves HTML
- Employees endpoint returns staff list
- Chat endpoint returns reply, steps, usage
- Gemini API responds
- LangSmith tracing configured
- Handler function returns reply

**Expected:** All 7 checks pass with "✓ All checks passed!"

## What We Will NOT Do

### Not changing given files
- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`
- No changes to `ui/` directory
- No changes to locked test file `tests/test_module1.py`
- No changes to `pyproject.toml` (library versions stay as given)

### Not adding extra features
- No conversation history (that's Module 3)
- No image handling (not in this module)
- No custom logging of retry attempts (keeping it simple)
- No token count validation beyond what Gemini provides
- No additional error types beyond `GeminiAPIError`

### Not touching configuration
- `.env` file stays as is (key already there)
- No new environment variables
- No changes to LangSmith setup

## Work Breakdown

This is one unit of work:
1. Add the `@retry` decorator with correct parameters
2. Implement the function body with timing, client creation, API call, and response extraction
3. Run all three test suites and verify they pass

The implementation is straightforward: about 15-20 lines of code with clear structure (timing wrapper, client call, response parsing, return dict).
