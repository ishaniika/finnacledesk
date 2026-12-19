# Module 3a: Requirement Verification Questions

## Question 1: Empty result handling
When an employee has no expense claims in the CSV (like E999 in the test), what should the tool return?

**A.** An empty list `[]`  
**B.** An error message saying "No claims found"  
**C.** `null` or `None`  
**D.** Other (please describe)

**Recommended**: A - The test `test_an_unknown_employee_gets_no_claims` expects an empty list, which is the standard JSON pattern.

**[Answer]:** A

## Question 2: Date field format in CSV vs JSON
The CSV has dates like "2026-12-07". Should the tool return them exactly as-is, or parse and reformat them?

**A.** Return exactly as in CSV: "2026-12-07"  
**B.** Parse and return as ISO datetime with time: "2026-12-07T00:00:00Z"  
**C.** Parse and return as different format: "07/12/2026"  
**D.** Other (please describe)

**Recommended**: A - The test checks for "2026-12-07" format, and the rules say "dates as YYYY-MM-DD".

**[Answer]:** A

## Question 3: Sorting for "newest first"
The CSV has two date fields: `expense_date` (when the expense occurred) and `submitted_on` (when the claim was filed). Which date should determine "newest first"?

**A.** `expense_date` - when the employee actually spent the money  
**B.** `submitted_on` - when the claim was filed  
**C.** `claim_id` - assuming higher IDs are newer  
**D.** Other (please describe)

**Recommended**: B - For employees viewing their claims, "newest" typically means "most recently submitted", which is more relevant for tracking claim status.

**[Answer]:** B

## Question 4: Handling missing or malformed CSV data
If a row in the CSV is missing a required field or has an invalid value, should the tool:

**A.** Skip that row and return only valid claims  
**B.** Raise an error and refuse to return any claims  
**C.** Return the row with `None` or empty string for missing fields  
**D.** Other (please describe)

**Recommended**: C - The CSV is controlled data (synthetic test data), but returning partial data is safer than failing entirely. For a learning module, showing all data helps debugging.

**[Answer]:** C

## Question 5: Amount field format
The CSV has amounts like "4200" and "650". Should these be returned as:

**A.** Integers: `4200`  
**B.** Floats: `4200.0`  
**C.** Strings: `"4200"`  
**D.** Other (please describe)

**Recommended**: A - The test doesn't specify, but amounts in rupees without decimal places are naturally integers. The description says "amounts in rupees" without mentioning decimals.

**[Answer]:** A

## Assumptions

1. **CSV file location**: The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root (confirmed by reading the file successfully).

2. **CSV format is stable**: The CSV has the exact columns shown in the test expectations: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

3. **No concurrent access issues**: Since this runs on the student's laptop and the CSV is read-only for this tool, we don't need file locking.

4. **Employee ID format**: Employee IDs follow the pattern "ENNN" (letter E followed by digits), as seen in the test cases and CSV data.

5. **All fields are returned**: The test checks for all 8 fields from the CSV, so we return complete claim records, not a subset.

6. **Character encoding**: The CSV is UTF-8 encoded, which Python's csv module handles by default.
