# Requirement Verification Questions - Module 5

## Q1: Token validation strictness
When `check_token()` finds a malformed token (wrong number of parts, claim_id doesn't match EXP-NNNN pattern, decision isn't "approve" or "reject", expiry isn't numeric, signature isn't 64 hex chars), should it:

A. Return ("invalid", "", "") immediately without checking the signature  
B. Try to parse what it can and check the signature anyway  
C. Log the validation failure before returning  
D. Other (please describe)

**Recommended:** A - Return immediately. If the form is wrong, the token is invalid; checking the signature wastes time and might leak timing information. The docstring says "wrong form" is one of the invalid cases.

[Answer]: A

---

## Q2: Signature comparison timing
The rule says to use `hmac.compare_digest` to avoid timing attacks. Should we:

A. Compare the computed signature with the provided signature directly  
B. First check if the provided signature has the right length (64 chars), then compare  
C. Convert both to bytes before comparing  
D. Other (please describe)

**Recommended:** C - Convert to bytes and compare. `hmac.compare_digest` works on bytes or strings, but the HMAC output is bytes, so converting both signatures to bytes is cleanest and matches the cryptographic intent.

[Answer]: C

---

## Q3: Expiry boundary condition
When `now` equals `expires_at` exactly, the token should be:

A. Expired (now >= expires_at)  
B. Still valid (now < expires_at)  
C. Invalid (treat boundary as an error)  
D. Other (please describe)

**Recommended:** A - Expired. The docstring says "now is at or after the expiry", so at the boundary the token has expired. This is the safer default.

[Answer]: A

---

## Q4: record_decision return value when not waiting
When the guarded UPDATE finds zero rows (the claim isn't waiting anymore), `record_decision()` should return:

A. False, meaning this click was not first  
B. None, to distinguish "not waiting" from "already decided"  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A - Return False. The docstring says "Return True if this click was first", implying False otherwise. The caller (approvals.py) checks the return value and handles it; False covers all "didn't record" cases.

[Answer]: A

---

## Q5: Database cursor usage in record_decision
To execute the guarded UPDATE and get the row count, we should:

A. Use `conn.execute()` and check `.rowcount` on the returned cursor  
B. Use `conn.cursor()` explicitly, then execute and check `.rowcount`  
C. Use `conn.total_changes` before and after  
D. Other (please describe)

**Recommended:** A - Use `conn.execute()` directly. It returns a cursor, and `.rowcount` tells us how many rows changed. This matches the existing code style in the project and is simpler than explicitly creating a cursor.

[Answer]: A

---

## Q6: Validation order in check_token
When checking a token, we should validate in this order:

A. Form, then signature, then expiry  
B. Form, then expiry, then signature  
C. Expiry, then form, then signature (fail fast on expired)  
D. Other (please describe)

**Recommended:** A - Form, then signature, then expiry. If the form is wrong, we return "invalid" immediately (Q1). If the form is right but the signature is wrong, that's also "invalid". Only if both pass do we check expiry, which returns "expired" (a different outcome). This order keeps the three outcomes clear.

[Answer]: A

---

## Assumptions

1. **The key is always valid:** `approvals.py` loads the key, so we assume it's always 32 bytes and exists. We don't validate the key parameter.

2. **The payload encoding is UTF-8:** The `sign()` docstring specifies "payload (as UTF-8)", so we always encode strings to UTF-8 before hashing.

3. **Claim IDs match EXP-NNNN:** The docstring and tests show claim IDs like "EXP-0035". We'll validate this pattern (EXP- followed by digits).

4. **Decisions are only "approve" or "reject":** The token validation checks these exact strings; no other values are valid.

5. **The signature is lowercase hex:** The `sign()` docstring says "64 lower-case hexadecimal characters", so we output lowercase and validate that the provided signature is lowercase hex.

6. **record_decision doesn't validate the claim exists:** The guarded UPDATE will simply match zero rows if the claim_id doesn't exist. The caller decides whether to handle that.
