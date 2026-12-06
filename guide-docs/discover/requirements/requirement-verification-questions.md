# Requirements Verification Questions: Module 4

## Question 1: Ordering of refusal rules
When both FIN-003 (deadline) and FIN-008 (duplicate) fail, which rule's ID should be in `decided_by`?

**Options:**
A. FIN-003 (deadline checked first)
B. FIN-008 (duplicate checked first)
C. The first one that was written in the code
D. Other (please describe)

**Recommended:** B (FIN-008). The locked test `test_a_duplicate_wins_over_the_deadline` shows that when a claim from 2026-11-01 (40 days old, past the deadline) matches an earlier claim from the same date, `decided_by` must be "FIN-008". This means duplicates take precedence over deadline refusals.

**Why:** Duplicate detection protects against fraud and must be checked even if the claim is also late. A duplicate is a stronger signal of a problem.

[Answer]:B

---

## Question 2: What counts as "extra spaces" in vendor names?
When comparing vendors ignoring "extra spaces", should we:

**Options:**
A. Collapse all runs of whitespace (spaces, tabs, newlines) to a single space and trim ends
B. Only collapse multiple consecutive spaces to one space
C. Remove all spaces entirely
D. Other (please describe)

**Recommended:** A (normalize all whitespace). The test shows `"Cafe  Aroma "` (double space, trailing space) must match `"CAFE AROMA"`. Collapsing any whitespace to single spaces and trimming handles tabs, newlines, and multiple spaces consistently.

**Why:** Receipt text can have unusual whitespace from OCR or formatting. Normalizing completely is the most robust way to match vendors.

[Answer]:A

---

## Question 3: Expense date format
The docstring says `expense_date` is "YYYY-MM-DD", but should the code handle dates that arrive as:

**Options:**
A. Always a string "YYYY-MM-DD", parse it to datetime.date
B. Always a datetime.date object already
C. Either string or date object; handle both
D. Other (please describe)

**Recommended:** A (always a string). The test fixture `claim()` and the given files show `expense_date` as a string. The rule is to compare dates as `datetime.date` objects, so we parse the string once at the start.

**Why:** The docstring specifies the format as "YYYY-MM-DD", which is a string format. Parsing to date objects lets us do date arithmetic for the 30-day check.

[Answer]:A

---

## Question 4: When all three rules pass but the grade has no meal limit
If a claim's grade is "4" (not in the rule card), should FIN-001 be marked as:

**Options:**
A. `passed: False`, and decision is "manager_review"
B. `passed: True` (no limit means unlimited), and decision is "approved"
C. Skip the check entirely
D. Other (please describe)

**Recommended:** A (`passed: False`, manager review). The test `test_no_known_limit_for_the_grade_goes_to_the_manager` shows a claim with grade "" goes to manager review. The docstring says "anything not clearly fine goes to a person, never to approval." No known limit is not clearly fine.

**Why:** A grade with no limit on the rule card could be a data error or a new grade not yet configured. It's safer to send it to a manager than to auto-approve with no limit at all.

[Answer]:A

---

## Question 5: Earlier claims date format
The `earlier_claims` list has dictionaries with `expense_date`. Should these dates be treated as:

**Options:**
A. Strings in "YYYY-MM-DD" format, parse them
B. Already datetime.date objects
C. Either; handle both
D. Other (please describe)

**Recommended:** A (strings, parse them). The test `test_a_duplicate_is_refused_by_fin_008` and the given `claim_decision.py` show earlier claims come from `claims_store.get_claims_for()`, which likely returns database rows with string dates. The duplicate set needs parsed dates as keys.

**Why:** Consistent with the main claim's `expense_date` format.

[Answer]:A

---

## Question 6: Check "checked" field verbosity
Each check needs a "checked" field showing what was compared. How detailed should it be?

**Options:**
A. Minimal: "2600 vs 2500" for the amount check
B. Descriptive: "Amount ₹2,600 against the limit ₹2,500 for grade 3"
C. Use the format `claim_decision.py` uses for its checks (with rupee formatting)
D. Other (please describe)

**Recommended:** B (descriptive with context). The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` exists and is truthy. Descriptive messages help debugging and show the student what was actually compared, including the grade and rule values.

**Why:** The module is about learning to make decisions transparent. Clear "checked" messages show exactly what the code compared.

[Answer]:B

---

## Assumptions

I am making these assumptions based on the locked tests and given files:

1. **The three rules run in order every time:** FIN-001 (meal limit), then FIN-003 (deadline), then FIN-008 (duplicate). All three checks appear in the `checks` list in this order, even if one fails. The first failure that is a refusal (FIN-003 or FIN-008) sets the decision.

2. **Date comparison for FIN-003:** An expense is "at most max_age_days old" if `(today - expense_date).days <= max_age_days`. So 30 days old passes, 31 fails (the test shows `2026-11-09` with today `2026-12-09` passes, `2026-11-08` fails).

3. **Vendor normalization for FIN-008:** Normalize by collapsing whitespace and converting to uppercase, e.g. `"Cafe  Aroma "` becomes `"CAFE AROMA"`. Build a set of `(normalized_vendor, date)` tuples from `earlier_claims` once, then check `(normalized_current_vendor, current_date) in earlier_set`.

4. **Decision priority:** If FIN-001 fails (over limit or no limit), the decision is "manager_review" with `decided_by` empty. If FIN-003 fails, decision is "refused" with `decided_by: "FIN-003"`. If FIN-008 fails, decision is "refused" with `decided_by: "FIN-008"`. FIN-008 wins if both FIN-003 and FIN-008 fail (the test confirms this). If all pass, decision is "approved" with `decided_by: "AUTO-001"`.

5. **Return structure:** The function returns a dict with keys `decision`, `decided_by`, and `checks`. The `checks` list has three dicts, one per rule, each with `rule_id`, `name`, `checked`, and `passed`.

If any of these assumptions are wrong, please correct me.
