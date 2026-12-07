# Code Generation Plan: Module 4 - decide_claim()

## Implementation Steps

### Step 1: Parse the expense date to a date object
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
- [x] Assign to variable `expense_date`

**Why:** We need to compare dates as `datetime.date` objects for the deadline check, not as strings. String comparison would give wrong results (e.g., "2026-02-01" > "2026-11-30" as strings).

---

### Step 2: Build the duplicate detection set
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that collapses all whitespace to single spaces, strips leading/trailing whitespace, and converts to uppercase
- [x] Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] For each earlier claim, parse its `expense_date` string to a date object and normalize its vendor
- [x] Assign to variable `earlier_set`

**Why:** Building the set once at the start makes duplicate checking O(1) per claim. Normalizing vendors (e.g., "Cafe  Aroma " becomes "CAFE AROMA") ensures we match vendors regardless of OCR whitespace oddities or capitalization.

---

### Step 3: Implement FIN-001 meal limit check
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the meal limit in `rules["meal_limit"].get(grade)`
- [x] If the grade has a limit and `claim["amount"] <= limit`, the check passes
- [x] Otherwise (no limit or over limit), the check fails
- [x] Create the check dict with `rule_id: "FIN-001"`, `name: "Meal limit for grade"`, `checked: "<descriptive message>"`, `passed: <bool>`
- [x] Add to `checks` list

**Why:** FIN-001 runs first. We use `.get()` so an unknown grade returns `None`, which we treat as a failure (not clearly fine). The "checked" message shows the amount, limit, and grade for transparency.

---

### Step 4: Implement FIN-003 deadline check
- [x] Calculate the age in days: `(today - expense_date).days`
- [x] If `age <= rules["max_age_days"]`, the check passes
- [x] Otherwise, the check fails
- [x] Create the check dict with `rule_id: "FIN-003"`, `name: "Expense age deadline"`, `checked: "<descriptive message>"`, `passed: <bool>`
- [x] Add to `checks` list

**Why:** FIN-003 runs second. The deadline is "at most N days old", so 30 days passes, 31 fails. We use `datetime.date` subtraction to get the age correctly.

---

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize the current claim's vendor using the helper function
- [x] Check if `(normalized_vendor, expense_date)` is in `earlier_set`
- [x] If not in the set, the check passes
- [x] If in the set, the check fails (duplicate)
- [x] Create the check dict with `rule_id: "FIN-008"`, `name: "Duplicate detection"`, `checked: "<descriptive message>"`, `passed: <bool>`
- [x] Add to `checks` list

**Why:** FIN-008 runs third. The check is a single set lookup, O(1). We show the vendor and date in the "checked" message.

---

### Step 6: Determine the decision and decided_by
- [x] Check if FIN-008 failed (duplicate): set `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else check if FIN-003 failed (deadline): set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else check if FIN-001 failed (meal limit): set `decision = "manager_review"`, `decided_by = ""`
- [x] Else all passed: set `decision = "approved"`, `decided_by = "AUTO-001"`

**Why:** Decision priority follows the requirements. FIN-008 (duplicate) wins over FIN-003 (deadline). FIN-001 failures go to manager review, not refusal. Only if all three pass do we approve.

---

### Step 7: Return the result dict
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

**Why:** This is the structure the tests expect and that `claim_decision.py` needs.

---

## Verification After Implementation

After writing the code, verify:
1. Run `uv run pytest tests/test_module4.py` - all 11 tests pass
2. Run `uv run pytest` - all earlier tests still pass
3. Run the end-to-end receipt test with RC-14
4. Run `uv run check.py` - all checks pass
