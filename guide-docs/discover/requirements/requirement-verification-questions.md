# Requirement Verification Questions - Module 4

## Question 1: Duplicate detection vendor normalization
When comparing vendors for duplicate detection, should we:
- **A. Convert to lowercase and collapse multiple spaces to one space** (Recommended)
- B. Convert to lowercase only, keeping all original spacing
- C. Remove all spaces entirely for comparison
- D. Other (please describe)

**Why A is recommended:** The docstring says "ignoring capitals and extra spaces" and shows "Cafe  Aroma" matching "CAFE AROMA". This means normalize by lowercasing and reducing runs of spaces to one space, which is what `claims_store.normalise_vendor()` does.

[Answer]: A

---

## Question 2: Check order and early exits
Should the function:
- **A. Run all three checks every time and report all results** (Recommended)
- B. Stop checking after the first failure (short-circuit)
- C. Only check rules relevant to the decision
- D. Other (please describe)

**Why A is recommended:** The test `test_a_duplicate_wins_over_the_deadline` expects both rules to be checked even when the duplicate rule fails first. The checks list in the result provides a full audit trail showing what was examined, which is important for transparency in financial decisions.

[Answer]: A

---

## Question 3: Date comparison for the deadline rule
When checking if an expense is 30 days old, should we:
- **A. Calculate (today - expense_date).days and compare to max_age_days** (Recommended)
- B. Add max_age_days to expense_date and check if the result is >= today
- C. Use calendar month boundaries
- D. Other (please describe)

**Why A is recommended:** The docstring says "30 days passes, 31 fails", and the tests show `expense_date="2026-11-09"` with `today=2026-12-09` passes (exactly 30 days), while `"2026-11-08"` fails (31 days). Subtracting and comparing `.days` is the clearest approach.

[Answer]: A

---

## Question 4: Missing or invalid grade handling
When an employee's grade is empty or not in the meal_limit dictionary, should we:
- **A. Set the check as failed and return "manager_review"** (Recommended)
- B. Use a default limit (e.g., the lowest grade's limit)
- C. Refuse the claim
- D. Other (please describe)

**Why A is recommended:** The docstring says "anything not clearly fine goes to manager_review" and "a grade with no limit on the rule card" is an example. The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this with grade="".

[Answer]: A

---

## Question 5: Check information content
Each check dictionary must include "checked" showing what was compared. For the duplicate check, should we show:
- **A. The normalized vendor and date being checked** (Recommended)
- B. The count of earlier claims examined
- C. The specific duplicate claim ID if found
- D. Other (please describe)

**Why A is recommended:** The test `test_each_check_says_what_was_compared` requires that `check["checked"]` is a non-empty string. Showing the vendor and date being checked makes it clear what was examined, without needing to know about claim IDs (which `decide_claim()` doesn't have access to).

[Answer]: A

---

## Question 6: Exact amount comparison
When comparing the amount to the meal limit, should amounts exactly equal to the limit:
- **A. Pass (<=)** (Recommended)
- B. Fail (strict <)
- C. Go to manager review
- D. Other (please describe)

**Why A is recommended:** The test `test_exactly_at_the_meal_limit_passes` explicitly confirms that `amount=2500` with a limit of `2500.0` for grade "3" should pass and be approved.

[Answer]: D--Each checked field must explain what was comapred in plain language .Display amounts as whole rupees with coma separator.

---

## Assumptions

1. **Date format:** The `expense_date` in the claim dictionary arrives as a string in "YYYY-MM-DD" format, which needs to be parsed to a `datetime.date` object for comparison.

2. **Vendor in earlier_claims:** Each item in `earlier_claims` has both "vendor" and "expense_date" keys, as shown in the test fixtures.

3. **Check structure:** Each check is a dictionary with keys: "rule_id", "name", "checked", "passed".

4. **Return structure:** The result dictionary has keys: "decision", "decided_by", "checks" (a list).

5. **Rule priority:** Duplicates (FIN-008) take priority over deadline (FIN-003) in the "decided_by" field when both fail, as shown in `test_a_duplicate_wins_over_the_deadline`.

6. **Amount type:** The `amount` in the claim arrives as a number (int or float), not a string.
