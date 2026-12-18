# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Add `Retrying` import from tenacity
- [x] Will use `Retrying` context manager instead of decorator for cleaner exception handling

**Why:** This handles temporary API failures (rate limits, server overload) without cluttering the main function logic. Tenacity's exponential backoff is a standard pattern for API retries.

### Step 2: Capture start time
- [x] Record `start_time = time.time()` at the beginning of the function body
- [x] This is inside the function so duration includes all retry attempts

**Why:** We need total elapsed time including retries, not just the successful call time.

### Step 3: Create the Gemini client and make the API call
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This follows the exact pattern from the module rules

**Why:** This is the core AI call. The `genai.Client` is instantiated fresh each call (simple, no state management). The `GenerateContentConfig` wraps the system instruction as Gemini expects.

### Step 4: Extract the reply text
- [x] Get text with `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Use empty string as fallback per the docstring

**Why:** The response might not have text in edge cases. The docstring explicitly says to return "" if there's no text.

### Step 5: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata`
- [x] Build dict: `{"input_tokens": usage_metadata.prompt_token_count, "output_tokens": usage_metadata.candidates_token_count, "total_tokens": usage_metadata.total_token_count}`
- [x] These are the exact field names Gemini uses

**Why:** LangSmith needs these exact counts for cost tracking. We read them directly from Gemini's response without any calculation or estimation.

### Step 6: Calculate duration
- [x] Record `end_time = time.time()` (using `time.time() - start_time`)
- [x] Calculate `duration = end_time - start_time`

**Why:** Shows total time including any retries and waits.

### Step 7: Return the result dict
- [x] Return dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata_dict, "duration": duration}`
- [x] This matches the format `handler.py` expects

**Why:** The handler extracts these exact keys to build the response to the user.

### Step 8: Handle retry exhaustion
- [ ] Wrap the retry decorator to catch when all 3 attempts fail
- [ ] Actually, tenacity will raise the last exception after retries exhausted
- [ ] Add `@retry(stop=..., wait=..., reraise=True)` so the exception propagates
- [ ] Then wrap the entire function call in a try-except that catches and re-raises as `GeminiAPIError`

**Wait - rethinking:** The retry decorator should be before `@traceable`. Let me adjust:
- [ ] Add `@retry` decorator right above the function def (after `@traceable`)
- [ ] Let exceptions propagate naturally - when retries are exhausted, tenacity re-raises the last exception
- [ ] Wrap the client call in a try-except inside the function to convert any exception to `GeminiAPIError`

**Actually, cleaner approach:** Use tenacity's `retry_error_callback` or just let it raise, then catch at the decorator level. But the simplest is:
- [ ] Let `@retry` handle the retries
- [ ] After retries exhausted, tenacity raises the original exception
- [ ] Catch any exception in the function body and raise `GeminiAPIError` with a message

**Final approach for Step 8:**
- [ ] The `@retry` decorator goes right before the function definition (line before `def call_gemini`)
- [ ] Wrap the client creation and API call in try-except
- [ ] On exception, raise `GeminiAPIError("Failed to call Gemini after retries")` or similar
- [ ] The retry decorator will catch this and retry, then after 3 attempts it will propagate the GeminiAPIError

### Step 9: Run unit tests
- [ ] Run `uv run pytest tests/test_module1.py`
- [ ] Verify all tests pass (live test skipped)
- [ ] Check output for "passed" summary

### Step 10: Run CLI test with real Gemini
- [ ] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [ ] Verify JSON response has reply and usage with non-zero tokens

### Step 11: Run full validation
- [ ] Run `uv run check.py`
- [ ] Verify all 7 checks pass

## Code Structure

```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""
    start_time = time.time()
    
    try:
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        
        # Extract reply
        reply = response.text if hasattr(response, 'text') and response.text else ""
        
        # Extract token counts
        usage = response.usage_metadata
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Calculate duration
        duration = time.time() - start_time
        
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # After retries exhausted, convert to GeminiAPIError
        raise GeminiAPIError(f"Gemini API call failed: {str(e)}")
```

**Wait:** The retry decorator will catch the GeminiAPIError and retry it too! We need to only raise GeminiAPIError AFTER retries are done. Let me reconsider...

**Correct approach:** 
- The `@retry` decorator retries on ANY exception
- After 3 attempts, it re-raises the last exception
- We need that last exception to be a GeminiAPIError
- So we convert exceptions to GeminiAPIError inside the function
- But then retry will retry GeminiAPIError too... which is fine! After 3 attempts it propagates to the handler

Actually, checking tenacity docs: by default it retries on all exceptions. So:
- Exceptions from genai call are retried (good)
- After 3 attempts, the last exception is raised
- We can either let the raw exception through, or catch and wrap it

The tests show `RuntimeError("503...")` being retried, which means we DON'T wrap in GeminiAPIError inside - we let raw exceptions bubble up to retry. Then after retry exhaustion, we catch and wrap.

**Final correct approach:**
- Let raw exceptions from genai call propagate (retry handles them)
- After tenacity exhausts retries, it will raise the last exception
- We need to catch this OUTSIDE the decorated function... but we can't because the decorator is on the function

**Actually simplest:** Wrap the genai call but NOT in GeminiAPIError - let it raise naturally. After retry exhaustion, tenacity raises it. The handler expects GeminiAPIError, so we need to convert. But if we convert inside, retry sees GeminiAPIError and retries that...

**Cleanest solution:** Use tenacity's `Retrying` iterator for explicit retry control.

```python
def call_gemini(...):
    start_time = time.time()
    
    try:
        for attempt in Retrying(stop=stop_after_attempt(3), 
                                wait=wait_exponential(multiplier=1, min=1, max=4)):
            with attempt:
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                response = client.models.generate_content(...)
        
        # extract reply, tokens, duration
        # return dict
        
    except Exception as e:
        raise GeminiAPIError(f"Failed after 3 attempts: {str(e)}")
```

This approach:
- Exceptions from `generate_content()` trigger automatic retry
- After 3 attempts, exception exits the loop
- We catch and convert to `GeminiAPIError`
- Duration includes all retry attempts and waits

### Step 8: Implement retry with tenacity
- [x] Import `Retrying` from tenacity (added to imports)
- [x] Wrap the entire function body in try-except
- [x] Use `for attempt in Retrying(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4)):`
- [x] Inside: `with attempt:` block containing client creation and API call
- [x] In except clause: raise `GeminiAPIError` with descriptive message

**Why:** The `Retrying` iterator gives us clean retry logic - it automatically retries on exceptions from the `with attempt:` block, waits between attempts, and after 3 failures lets the exception propagate for us to convert to `GeminiAPIError`.

### Step 9: Run unit tests
- [ ] Run `uv run pytest tests/test_module1.py`
- [ ] Verify all tests pass (live test skipped)
- [ ] Check output for "passed" summary

### Step 10: Run CLI test with real Gemini
- [ ] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [ ] Verify JSON response has reply and usage with non-zero tokens

### Step 11: Run full validation
- [ ] Run `uv run check.py`
- [ ] Verify all 7 checks pass

## Final Code Structure

```python
from tenacity import Retrying, stop_after_attempt, wait_exponential

@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...(docstring unchanged)..."""
    start_time = time.time()
    
    try:
        # Retry loop: up to 3 attempts with exponential backoff
        for attempt in Retrying(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=1, max=4)
        ):
            with attempt:
                # Create client and call Gemini
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=message_text,
                    config=types.GenerateContentConfig(system_instruction=system_instruction)
                )
        
        # Extract reply text (empty string if none)
        reply = response.text if hasattr(response, 'text') and response.text else ""
        
        # Extract token counts from usage_metadata
        usage = response.usage_metadata
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Calculate duration (includes all retry attempts)
        duration = time.time() - start_time
        
        # Return result dict
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # After 3 failed attempts, raise our custom error
        raise GeminiAPIError(f"Failed to call Gemini after 3 attempts: {str(e)}")
```

