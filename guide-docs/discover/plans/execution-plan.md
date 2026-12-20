# Execution Plan - Module 5

## Files to Change

### 1. `links.py` - Implement the four functions
The only application code file that changes. Currently has four empty functions with docstrings; we fill them in.

**Changes:**
- Add imports: `import hmac`, `import hashlib`, `import re`
- Implement `sign()`: Create HMAC-SHA256, return as 64 lowercase hex characters
- Implement `make_token()`: Build the four-part token with signature
- Implement `check_token()`: Validate form (regex for claim_id, check decision/expiry/signature format), verify signature with `hmac.compare_digest`, check expiry boundary
- Implement `record_decision()`: Execute guarded UPDATE, return True if rowcount is 1, False otherwise

## Tests to Write

No new test files. The module provides `tests/test_module5.py` (locked - we don't change it). It has eight test functions covering:
- Signature generation and uniqueness
- Good token acceptance
- Changed character rejection
- Wrong key rejection
- Malformed token rejection
- Expired token rejection
- First click recording
- Second click refusal
- Non-waiting claim protection

We will run these tests to verify the implementation.

## Tests to Run

1. **Unit tests for Module 5:** `uv run pytest tests/test_module5.py` - must pass all eight tests
2. **All module tests:** `uv run pytest` - ensures earlier modules still work
3. **Code quality:** `uv run check.py` - linting and formatting
4. **Manual verification:** `uv run approvals.py list` - shows waiting claims with links
5. **Manual decision test:** `uv run approvals.py decide "<link>"` - records decision once

## What We Will Not Do

- Change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given)
- Add logging or print statements in `links.py` (key secrecy, plus it's not needed)
- Create the secret key file (approvals.py does this automatically on first run)
- Add input validation beyond what the docstrings specify (like checking if key is 32 bytes - the caller ensures this)
- Add web server code or routes (approval_pages.py already has them)
- File RC-10 as E013 unless no claim is waiting (success criteria says only file if needed)

## Implementation Order

1. `sign()` - simplest, no dependencies
2. `make_token()` - calls `sign()`
3. `check_token()` - most complex, uses `sign()` for verification
4. `record_decision()` - independent, database only
