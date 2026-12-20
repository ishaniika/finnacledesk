# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three business rules.

**Why:** This is the only deliverable for Module 4. The function must remain pure (no I/O) and implement FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (duplicate detection).

**How:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from earlier_claims for efficient duplicate lookup
- Implement each of the three checks in order, recording what was compared
- Apply decision logic: refused if duplicate or late, approved only if all pass, otherwise manager review
- Return the decision dictionary with decided_by and the full checks list

## Tests to Write

No new test files needed. All tests exist in the locked file `tests/test_module4.py` (11 tests).

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — all 11 tests must pass
2. **Full test suite:** `uv run pytest` — all tests from earlier modules must still pass
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — should give "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — all checks must pass

## What We Will Not Do

- No changes to any other files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` are given and work as-is)
- No changes to the locked test file `tests/test_module4.py`
- No new business rules beyond the three specified (FIN-001, FIN-003, FIN-008)
- No AI calls, file reads, database access, or clock checks inside `decide_claim()` — it stays pure
- No additional features or abstractions beyond what the docstring contract requires
