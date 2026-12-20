# Requirements - Module 4: Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three business rules applied in pure Python code with no AI, file access, or database calls.

## Functional Requirements

### FR1: FIN-001 Meal Limit Check
The function checks if the claim amount is at or under the meal limit for the employee's grade. Each grade (1, 2, 3) has a different limit from the rules dictionary. An amount exactly equal to the limit passes. If the grade is missing or not in the rules, the check fails and the claim goes to manager review (not approval).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: FIN-003 Deadline Check
The function checks if the expense date is at most `max_age_days` (30) days before today. Dates are compared as `datetime.date` objects, never as strings. The check calculates `(today - expense_date).days` and passes if the result is ≤ 30. An expense exactly 30 days old passes; 31 days fails and the claim is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: FIN-008 Duplicate Check
The function refuses a claim if an earlier claim from the same employee has the same vendor and expense date. Vendors are compared ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". The function builds a set of normalized (vendor, date) pairs once from `earlier_claims` for efficient lookup. A duplicate is refused with decided_by "FIN-008", and this takes priority over a deadline failure.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Decision Logic
All three checks run every time, building a full audit trail. The decision is:
- **"refused"** if the duplicate check fails (decided_by "FIN-008"), or if no duplicate but the deadline check fails (decided_by "FIN-003")
- **"approved"** with decided_by "AUTO-001" only if all three checks pass
- **"manager_review"** with decided_by "" for anything not clearly fine: over the limit, unknown grade, or any other unclear situation

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### FR5: Check Audit Trail
The function returns a list of checks, one per rule, in order (FIN-001, FIN-003, FIN-008). Each check is a dictionary with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `name`: a short description of what the rule checks
- `checked`: a string showing what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: boolean True or False

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure Function - No External Calls
The function makes no AI calls, reads no files, accesses no database, and doesn't check the system clock. Everything it needs arrives as arguments. This makes it impossible for an attacker to fool the decision by manipulating a receipt's text (the AI reads the receipt, but the decision happens in code that can't be talked into anything).

**Enforced by:** Function signature and implementation; tested with unit tests that pass only plain data.

### G2: Safe Defaults - Unclear Means Review
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, missing grade, grade with no known limit. The function never guesses or assumes; when in doubt, a person decides.

**Enforced by:** Decision logic checks; tested with `test_no_known_limit_for_the_grade_goes_to_the_manager` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`.

### G3: Transparent Decisions - Full Audit Trail
Every decision includes the full list of checks with what was compared and whether it passed. This creates a transparent audit trail showing exactly why a claim was approved, refused, or sent for review. No decision is made in a black box.

**Enforced by:** Return structure requires all checks; tested with `test_each_check_says_what_was_compared`.

### G4: Duplicate Priority - Prevent Double Payment
When both duplicate and deadline checks fail, the duplicate (FIN-008) is reported as the reason, because preventing a double payment is more critical than enforcing a deadline.

**Enforced by:** Decision logic ordering; tested with `test_a_duplicate_wins_over_the_deadline`.

## Testing

Each functional requirement maps to specific unit tests in `tests/test_module4.py` (11 tests total). The tests use fixed dates and rule data with no external dependencies. Success means all tests pass, plus integration testing through `ask.py` with receipt RC-14 to confirm the full flow from photo to decision.
