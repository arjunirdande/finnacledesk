"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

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
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: collapse whitespace, strip, uppercase."""
        return " ".join(vendor.split()).upper()

    # Step 1: Parse the expense date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])

    # Step 2: Build the duplicate detection set
    earlier_set = {
        (normalize_vendor(ec["vendor"]), date.fromisoformat(ec["expense_date"]))
        for ec in earlier_claims
    }

    # Initialize checks list
    checks = []

    # Step 3: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limit = rules["meal_limit"].get(grade)
    
    if meal_limit is not None and amount <= meal_limit:
        fin001_passed = True
        checked_msg = f"Amount ₹{amount:,.2f} at or under limit ₹{meal_limit:,.2f} for grade {grade}"
    elif meal_limit is not None:
        fin001_passed = False
        checked_msg = f"Amount ₹{amount:,.2f} over limit ₹{meal_limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        checked_msg = f"No meal limit found for grade '{grade}'"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })

    # Step 4: FIN-003 deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    if fin003_passed:
        checked_msg = f"Expense date {expense_date} is {age_days} days old (limit {max_age_days} days)"
    else:
        checked_msg = f"Expense date {expense_date} is {age_days} days old (limit {max_age_days} days)"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense age deadline",
        "checked": checked_msg,
        "passed": fin003_passed
    })

    # Step 5: FIN-008 duplicate check
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    fin008_passed = not is_duplicate
    
    if fin008_passed:
        checked_msg = f"No duplicate found for vendor '{claim['vendor']}' on {expense_date}"
    else:
        checked_msg = f"Duplicate found: vendor '{claim['vendor']}' on {expense_date}"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": checked_msg,
        "passed": fin008_passed
    })

    # Step 6: Determine the decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"

    # Step 7: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
