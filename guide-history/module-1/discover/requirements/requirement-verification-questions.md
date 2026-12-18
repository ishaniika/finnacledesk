# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (network error, rate limit, server error), should the retry logic handle all exception types, or only specific ones?

**Options:**
- A. Retry all exceptions from the Gemini API (network errors, rate limits, server errors, etc.)
- B. Retry only rate-limit and temporary server errors (503, 429), but fail immediately on other errors
- C. Retry only specific exception types listed in the genai library documentation
- D. Other (please describe)

**Recommended:** A
**Why:** The tests show `RuntimeError("503 The model is overloaded")` being retried, suggesting we should retry broadly. This makes the desk more resilient to temporary issues. If Gemini returns a permanent error (like invalid request), retrying won't help, but 3 attempts is a reasonable limit.

[Answer]: A

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or None), what should the reply field contain?

**Options:**
- A. Empty string "" (as the docstring suggests)
- B. A default message like "No response generated"
- C. Raise an exception since this is unexpected
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring explicitly says `reply: the answer's text ("" if there is none)`. An empty string is clean and lets the caller decide how to handle it.

[Answer]: A

---

## Question 3: Duration calculation
Should the duration include only the successful API call time, or the total time including all retry attempts?

**Options:**
- A. Total time including all retry attempts and waits
- B. Only the final successful call's time
- C. Sum of all call attempts (excluding wait times between retries)
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring says "the seconds the call took, including any retries." This gives a true picture of how long the employee waited for their answer.

[Answer]: A

---

## Question 4: Logging during retries
Should the function log retry attempts (for debugging), or stay silent and only let tenacity handle it?

**Options:**
- A. Log each retry attempt with logger.warning() or logger.info()
- B. Let tenacity handle logging (it has built-in retry logging capabilities)
- C. No logging—keep the function simple
- D. Other (please describe)

**Recommended:** C (initially), mention B as an option
**Why:** The existing code has a logger set up, but the tests don't check for logging. Keeping it simple first ensures we pass tests. If debugging is needed later, tenacity's `before_sleep_log` can be added easily.

[Answer]: C

---

## Question 5: Token count validation
Should we validate that token counts are positive integers, or trust Gemini's response?

**Options:**
- A. Trust Gemini's response and pass through whatever usage_metadata contains
- B. Validate that counts are non-negative integers, raise error if not
- C. Provide default values (0) if usage_metadata is missing or invalid
- D. Other (please describe)

**Recommended:** A
**Why:** The tests expect us to read the real token counts from the response. Validation adds complexity. If Gemini sends bad data, it's better to surface that than hide it with defaults.

[Answer]: A

---

## Assumptions

1. **API key security:** The `.env` file is never committed to git, and the key check at Finish will verify this.

2. **Gemini client behavior:** The `genai.Client().models.generate_content()` call returns an object with `.text` and `.usage_metadata` attributes, as shown in the test file's FakeClient.

3. **Retry behavior:** Tenacity's decorators work with the `@traceable` decorator from LangSmith without conflicts.

4. **Error message:** When all retries fail, the `GeminiAPIError` message can be generic (e.g., "Failed after 3 attempts") since `handler.py` already provides the user-friendly message.

5. **System instruction format:** Passing `system_instruction` as a string to `GenerateContentConfig` is the correct API usage for the google-genai library.
