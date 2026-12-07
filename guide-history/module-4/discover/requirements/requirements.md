# Requirements: Module 4 - decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent to a manager, using three finance rules in pure Python. The function must be testable without touching files, the database, or the system clock.

## Functional Requirements

### FR-1: Check FIN-001 meal limit by grade
The function checks the claim amount against the meal limit for the employee's grade from the rules dict. The check passes if the amount is at or under the limit. If the grade has no limit in the rules, the check fails (not clearly fine goes to a manager, never to approval). The check records what was compared: the amount, the limit, and the grade.

**Test:** `test_exactly_at_the_meal_limit_passes` shows ₹2,500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` shows ₹2,501 goes to manager review. `test_no_known_limit_for_the_grade_goes_to_the_manager` shows an empty grade goes to manager review.

### FR-2: Check FIN-003 deadline (30 days)
The function checks that the expense date is at most `max_age_days` old (30 days) from today. It parses the expense date string to a `datetime.date` object and compares it to today as a date, not as text. An expense exactly 30 days old passes; 31 days old fails and is refused with `decided_by: "FIN-003"`. The check records the expense date, today's date, and the age in days.

**Test:** `test_thirty_days_old_passes` shows expense date 2026-11-09 with today 2026-12-09 (30 days) passes. `test_thirty_one_days_old_is_refused_by_fin_003` shows 2026-11-08 (31 days) is refused.

### FR-3: Check FIN-008 duplicate detection
The function checks that no earlier claim from this employee has the same vendor and expense date. Vendors are normalized: all whitespace collapsed to single spaces, trimmed, and converted to uppercase. The function builds a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start, then checks the current claim's pair in one lookup. A duplicate is refused with `decided_by: "FIN-008"`. The check records the vendor and date checked.

**Test:** `test_a_duplicate_is_refused_by_fin_008` shows "Cafe  Aroma " (double space, trailing space) on 2026-12-07 matches earlier claim "CAFE AROMA" on the same date. `test_same_vendor_on_another_day_is_not_a_duplicate` shows the same vendor on a different date is not a duplicate.

### FR-4: Decision priority and return structure
All three checks run in order (FIN-001, FIN-003, FIN-008) and all appear in the `checks` list, even if one fails. The decision follows this priority:
- If FIN-008 fails (duplicate): `decision: "refused"`, `decided_by: "FIN-008"`. Duplicates win over deadline failures.
- Else if FIN-003 fails (too old): `decision: "refused"`, `decided_by: "FIN-003"`.
- Else if FIN-001 fails (over limit or no limit): `decision: "manager_review"`, `decided_by: ""`.
- Else all pass: `decision: "approved"`, `decided_by: "AUTO-001"`.

Each check in the `checks` list is a dict with `rule_id`, `name`, `checked` (a descriptive string of what was compared), and `passed` (boolean).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` shows all three checks present and passed, decision "approved". `test_a_duplicate_wins_over_the_deadline` shows FIN-008 wins when both FIN-003 and FIN-008 fail.

## Guardrails

### GR-1: Pure function - no side effects
`decide_claim()` performs no AI calls, file I/O, database queries, or system clock access. Everything it needs arrives as arguments. This makes the function deterministic and testable: the same inputs always produce the same output, so we can verify the logic in tests without setting up a database or mocking the clock.

**Enforcement:** The function signature has only four parameters (claim, rules, earlier_claims, today). The function body uses only those parameters and the Python standard library for date parsing and string operations. No imports of files, database, or AI modules.

### GR-2: Fail-safe decision logic
Anything not clearly fine goes to "manager_review", never to "approved". This includes claims over the limit, grades with no limit on the rule card, or any unexpected condition. Only claims that pass all three rules are approved. Refusals (duplicate or deadline) always stand.

**Enforcement:** The decision logic checks for explicit pass conditions (amount <= limit, grade in rules, age <= 30 days, not a duplicate). If FIN-001 fails for any reason, the decision is "manager_review". The function never returns "approved" unless all three checks have `passed: True`.

### GR-3: Efficient duplicate detection
Duplicates are found with a set of (vendor, date) pairs built once from `earlier_claims`. Each check is a single set lookup, O(1), regardless of how many earlier claims exist. This keeps the function fast even with hundreds of claims.

**Enforcement:** The function builds the duplicate set once before the checks, using a set comprehension or loop. The FIN-008 check does `(normalized_vendor, date) in earlier_set`, not a loop over `earlier_claims`.

### GR-4: Transparent decisions
Each check records what was compared in a descriptive "checked" string. The return dict includes all three checks with their pass/fail status, so a person reviewing the decision can see exactly what the code compared and why it decided as it did.

**Enforcement:** Each check dict has a "checked" field with a human-readable string such as "Amount ₹2,600 against limit ₹2,500 for grade 3" or "Expense date 2026-11-08 is 31 days old (limit 30 days)". The test `test_each_check_says_what_was_compared` verifies this field exists and is truthy.
