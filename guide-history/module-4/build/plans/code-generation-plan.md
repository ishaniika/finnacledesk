# Code Generation Plan - Module 4

## Steps

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object using `datetime.date.fromisoformat()`
  - Why: The docstring says "compare dates as dates (datetime.date), never as text" and the expense_date arrives as a string in "YYYY-MM-DD" format

- [x] **Step 2:** Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate detection
  - Why: This allows O(1) lookup for duplicates. Normalize vendors by converting to lowercase and collapsing multiple spaces to one space using regex `re.sub(r"\s+", " ", vendor.strip()).lower()`

- [x] **Step 3:** Implement FIN-001 meal limit check
  - Get the limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`
  - If no limit found, the check fails (passed=False)
  - If limit exists, check if `claim["amount"] <= limit`
  - Record in checks list with rule_id="FIN-001", name describing the check, checked showing the amount vs limit comparison, and passed boolean

- [x] **Step 4:** Implement FIN-003 deadline check
  - Calculate age: `(today - expense_date).days`
  - Check if age <= `rules["max_age_days"]`
  - Record in checks list with rule_id="FIN-003", name, checked showing the age comparison, and passed boolean

- [x] **Step 5:** Implement FIN-008 duplicate check
  - Normalize the claim's vendor the same way as in Step 2
  - Check if (normalized_vendor, expense_date_string) is in the set built in Step 2
  - Record in checks list with rule_id="FIN-008", name, checked showing what was looked up, and passed boolean

- [x] **Step 6:** Apply decision logic based on the three checks
  - If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
  - Else if FIN-003 failed (late): decision="refused", decided_by="FIN-003"
  - Else if all three passed: decision="approved", decided_by="AUTO-001"
  - Else (FIN-001 failed or unclear): decision="manager_review", decided_by=""

- [x] **Step 7:** Return the result dictionary with keys: decision, decided_by, checks

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 9:** Run `uv run pytest` and verify all tests from earlier modules still pass

- [x] **Step 10:** Run integration test with RC-14: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"

- [x] **Step 11:** Run `uv run check.py` and verify all checks pass
