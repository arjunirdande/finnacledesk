# Execution Plan: Module 4 - decide_claim()

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (lines after the docstring).

**Why:** This is the only application code file we're changing. The function signature and docstring are already correct; we're replacing the `raise NotImplementedError` with the working implementation.

**Changes:**
- Parse the claim's expense date string to a `datetime.date` object
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for duplicate detection
- Run three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
- Determine the decision and `decided_by` based on which checks pass
- Return the dict with `decision`, `decided_by`, and `checks`

## Tests to Run

### 1. `uv run pytest tests/test_module4.py`
**What:** The 11 locked tests for `decide_claim()`.

**Why:** These tests define the contract. They must all pass before the module is complete.

### 2. `uv run pytest`
**What:** All tests in the project, including earlier modules.

**Why:** Ensures we haven't broken anything that was already working.

### 3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`
**What:** End-to-end test through the chat page route: upload a receipt, confirm it, check that it's approved.

**Why:** Verifies that `decide_claim()` works in the full application, not just in isolated tests. Uses RC-14, not RC-01, so the student's manual checks won't see a duplicate.

### 4. `uv run check.py`
**What:** Code quality checks (linting, formatting, type hints).

**Why:** Ensures the code meets the project's standards.

## What We Will Not Do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or `tests/test_module4.py` are given and locked. We use them as they are.

- **Not adding new features:** The scope is filling in `decide_claim()` with the three rules. We won't add extra validation, logging, or error handling beyond what the tests require.

- **Not touching other test files:** We're only verifying that our changes pass the existing tests. If we want to add extra tests, they go in a new file, but that's optional.

## Summary

One file changes (`claim_rules.py`), four test commands run, and we're done. The work is small and focused: implement three rules in pure Python, return the right structure, and make all the tests pass.
