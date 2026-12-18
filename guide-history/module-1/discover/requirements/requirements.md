# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI model and return answers with accurate token usage data. The function must handle temporary failures gracefully and provide reliable cost tracking for LangSmith.

## Functional Requirements

### FR1: AI Request and Response
**What:** The function sends `message_text` to Gemini with the given `system_instruction` and returns the AI's reply.

**How:** 
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's context)
- Extract the response text; if none exists, use empty string `""`

**Test:** `test_it_returns_the_answer()` verifies the reply is returned; `test_it_sends_the_question_and_the_instruction()` confirms correct parameters are passed.

### FR2: Accurate Token Tracking
**What:** Return the exact token counts that Gemini charges, never estimated or invented values.

**How:**
- Read from response's `usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- Return these in a `usage_metadata` dict

**Why:** LangSmith calculates costs from these numbers. Wrong counts mean wrong billing data.

**Test:** `test_it_returns_the_real_token_counts()` checks all three counts match the response.

### FR3: Retry on Failure
**What:** If the API call fails (network error, rate limit, server overload), retry up to 3 times total before giving up.

**How:**
- Use tenacity's `@retry` decorator with:
  - `stop_after_attempt(3)` - maximum 3 attempts
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s
- If all 3 attempts fail, raise `GeminiAPIError` with a brief message
- Retry applies to all exceptions from the Gemini call

**Why:** Temporary issues (rate limits, server overload) are common with AI APIs. Retrying makes the desk reliable.

**Test:** `test_a_failure_is_retried()` verifies a failed call is retried; `test_it_gives_up_after_three_attempts()` confirms it stops after 3 attempts.

### FR4: Call Duration
**What:** Report how long the call took, including all retries and waits.

**How:**
- Record start time before the call
- Record end time after success or final failure
- Return `duration` as seconds (float)

**Why:** Shows employees and operators how responsive the desk is.

**Test:** `test_it_reports_how_long_the_call_took()` checks duration is a non-negative number.

### FR5: Return Format
**What:** Return a dict with three keys: `reply`, `usage_metadata`, `duration`.

**How:**
```python
{
    "reply": str,  # answer text, "" if none
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float  # seconds
}
```

**Test:** All tests expect this structure; `handler.py` reads these exact keys.

## Guardrails

### G1: API Key Security
**Must never:** Print, log, or write the API key to any file.

**How enforced:**
- Key is read with `os.getenv()` only
- Never passed to logger or print statements
- Final key check scans staged files before commit

**Test:** Manual check at Finish stage using git grep on staged files.

### G2: Preserve Existing Infrastructure
**Must never:** Change the `@traceable` decorator, imports, `MODEL_NAME`, or library versions.

**How enforced:**
- Only the function body between the docstring and `raise NotImplementedError` is changed
- All other lines in `gemini_client.py` stay exactly as given
- No changes to `pyproject.toml` versions

**Test:** Visual inspection; tests will fail if signature or decorator is altered.

### G3: Real Token Counts Only
**Must never:** Estimate, calculate, or invent token counts.

**How enforced:**
- Counts come directly from `response.usage_metadata` only
- No fallback values, no defaults, no math

**Why:** LangSmith cost tracking depends on accurate data.

**Test:** `test_it_returns_the_real_token_counts()` explicitly checks this.

## Summary
This module adds the missing AI call to FinnacleDesk. The function sends questions to Gemini, retries when necessary, and returns answers with exact token counts for cost tracking. It handles failures gracefully (3 retries with exponential backoff) and reports complete timing data. The API key stays secure in `.env` and never appears in code or logs.
