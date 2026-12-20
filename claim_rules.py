"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense_date string to a datetime.date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build a set of normalized (vendor, date) pairs from earlier_claims
    def normalize_vendor(vendor: str) -> str:
        """Lowercase and collapse multiple spaces to one."""
        return re.sub(r"\s+", " ", vendor.strip()).lower()
    
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    checks = []
    
    # Step 3: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limit = rules["meal_limit"].get(grade)
    
    if meal_limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no meal limit in the rules"
    else:
        fin001_passed = amount <= meal_limit
        # Display amounts as whole rupees with comma separator
        amount_str = f"₹{int(amount):,}" if amount == int(amount) else f"₹{amount:,.2f}"
        limit_str = f"₹{int(meal_limit):,}" if meal_limit == int(meal_limit) else f"₹{meal_limit:,.2f}"
        fin001_checked = f"{amount_str} against limit {limit_str} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    })
    
    # Step 4: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old (limit {max_age} days)"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    })
    
    # Step 5: FIN-008 duplicate check
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: {'duplicate found' if is_duplicate else 'no duplicate'}"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    })
    
    # Step 6: Apply decision logic
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed:
        # All three rules pass (we know FIN-003 and FIN-008 passed to get here)
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or unclear (e.g., no limit for grade)
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
