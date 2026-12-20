# Code Generation Plan - Module 5

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file

**Why:** We need `hmac` and `hashlib` for HMAC-SHA256 signature generation, and `re` for validating the token's claim_id pattern (EXP-NNNN).

## Step 2: Implement sign() function
- [x] Encode payload to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return digest as lowercase hex: `.hexdigest()`

**Why:** This creates the cryptographic signature that proves a token came from us. The HMAC uses SHA256 as the hash function. The hexdigest() method gives us exactly 64 lowercase hex characters.

## Step 3: Implement make_token() function
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

**Why:** The token format is four dot-separated parts. The first three parts become the payload to sign, ensuring any change to claim_id, decision, or expires_at breaks the signature.

## Step 4: Implement check_token() - form validation
- [x] Split the token on dots: `parts = token.split('.')`
- [x] Check we have exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using `re.match()`; if not, return `("invalid", "", "")`
- [x] Check decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Check expiry_str is numeric (try int conversion in try/except); if not, return `("invalid", "", "")`
- [x] Check provided_sig is exactly 64 lowercase hex characters using `re.match('^[0-9a-f]{64}$', provided_sig)`; if not, return `("invalid", "", "")`

**Why:** We validate the form before computing expensive HMAC operations. If any part has the wrong format, the token is invalid immediately. This prevents timing attacks and wasted computation.

## Step 5: Implement check_token() - signature verification
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Convert both signatures to bytes for comparison
- [x] Compare using `hmac.compare_digest(expected_sig.encode('utf-8'), provided_sig.encode('utf-8'))`
- [x] If they don't match, return `("invalid", "", "")`

**Why:** We use hmac.compare_digest to avoid timing attacks. Converting to bytes ensures the comparison is constant-time. If the signature doesn't match, someone tampered with the token or used the wrong key.

## Step 6: Implement check_token() - expiry check
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)` (we already validated it's numeric)
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

**Why:** Only after form and signature validation do we check expiry. This keeps the three outcomes clear: "invalid" for bad form or signature, "expired" for valid but old tokens, "ok" for valid and current tokens.

## Step 7: Implement record_decision() function
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `changed = cursor.rowcount`
- [x] Return `changed == 1`

**Why:** The WHERE clause includes both claim_id and status='manager_review', so only one transaction can change a waiting claim. The rowcount tells us if we were first (1) or not (0). We don't commit because approvals.py manages the transaction.

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all eight tests pass
- [x] Run `uv run pytest` to ensure earlier modules still work
- [x] Run `uv run check.py` for linting and formatting

**Why:** The tests verify each requirement: signature generation, token construction, validation (form/signature/expiry), and atomic decision recording. Running all tests ensures we didn't break existing functionality.
