# Requirements - Module 5: Signed Approval Links

## Goal
Enable managers to approve or reject expense claims through secure, time-limited links that cannot be forged and record decisions atomically, ensuring only the first click counts even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` computes an HMAC-SHA256 signature over a UTF-8 encoded payload using the provided key, returning exactly 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the output matches a known HMAC value, that different inputs produce different signatures, and that the output contains only lowercase hex characters.

### FR2: Token Construction
`make_token(claim_id, decision, expires_at, key)` builds a token in the exact format: `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** `test_a_good_link_works()` checks the token has four dot-separated parts and that `check_token()` accepts it as valid.

### FR3: Token Validation - Form and Signature
`check_token(token, key, now)` validates the token's structure (four parts: EXP-NNNN claim_id, "approve" or "reject" decision, numeric expiry, 64 lowercase hex signature). If the form is correct, it recomputes the signature and compares it with `hmac.compare_digest` (converted to bytes). Any mismatch returns `("invalid", "", "")`.

**How tested:** `test_a_badly_formed_token_is_refused()` tests various malformed tokens. `test_a_changed_letter_is_refused()` verifies that changing any part invalidates the token. `test_a_link_signed_with_another_key_is_refused()` confirms signature verification works.

### FR4: Token Validation - Expiry
After passing form and signature checks, `check_token()` compares `now` to `expires_at`. If `now >= expires_at`, it returns `("expired", claim_id, decision)`. Otherwise it returns `("ok", claim_id, decision)`.

**How tested:** `test_an_expired_link_is_refused()` checks tokens with `expires_at < now` and `expires_at == now` both return "expired".

### FR5: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` executes one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. It checks the cursor's `.rowcount`: 1 means this was the first click (return True), 0 means someone else decided already (return False). It does not commit.

**How tested:** `test_the_first_click_records_the_decision()` verifies the first call returns True and updates the row. `test_a_second_click_changes_nothing()` confirms a second call returns False and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` checks claims with other statuses aren't modified.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared with `hmac.compare_digest`, never with `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess correct signature bytes one at a time.

**Code enforcement:** `check_token()` converts both the computed signature and provided signature to bytes, then uses `hmac.compare_digest(computed_bytes, provided_bytes)`. The validation order (form first) also prevents timing leaks: if the form is wrong, we return immediately without computing the HMAC.

### G2: Race-Condition-Free Decision Recording
Two concurrent clicks on the same claim must not both succeed. The database UPDATE includes `status = 'manager_review'` in its WHERE clause, so only one transaction can change the status from `manager_review` to something else; the second sees zero matching rows.

**Code enforcement:** `record_decision()` uses a single guarded UPDATE with no separate read. The WHERE clause is `claim_id = ? AND status = 'manager_review'`. The `.rowcount` after execution tells us if this transaction was first (1) or not (0). No commit happens in this function; `approvals.py` manages the transaction boundary.

### G3: Secret Key Never Leaves links.py's Scope
The signing key must never be printed, logged, or committed to version control. `data/approval.key` is already in `.gitignore`. Code accepts the key as a `bytes` parameter and uses it only for HMAC computation.

**Code enforcement:** None of the four functions in `links.py` print or log the key. They accept it as a parameter and pass it directly to `hmac.new()`. The finish checklist verifies no keys are staged for commit.

## Out of Scope
- Creating or reading the approval key (handled by `approvals.py`)
- Storing link expiry in the database (handled by `approvals.py`)
- Web pages or HTML generation (handled by `approval_pages.py`)
- Calling these functions from the web server or CLI (handled by `approvals.py`)
