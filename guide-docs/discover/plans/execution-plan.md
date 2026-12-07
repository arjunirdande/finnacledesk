# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: Compute HMAC-SHA256 of payload with key, return as 64 hex characters
- `make_token()`: Build the token string claim_id.decision.expiry.signature
- `check_token()`: Validate token form, verify signature, check expiry
- `record_decision()`: Execute guarded UPDATE to record decision atomically

## Tests to Run

### 1. Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify:
- `sign()` produces correct HMAC-SHA256 hex output
- `make_token()` assembles tokens correctly
- `check_token()` validates form, signature, and expiry
- `record_decision()` implements first-click-wins with guarded UPDATE

### 2. All project tests
Run `uv run pytest` to ensure earlier modules still pass.

### 3. Terminal commands
Run `uv run approvals.py list` to verify links are generated.
Run `uv run approvals.py decide "<link>"` to verify decisions are recorded once.

### 4. Code quality
Run `uv run check.py` to verify code style and quality.

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Change the given files `approvals.py` or `approval_pages.py`
- Add transaction management (commit/rollback) to `record_decision()`
- Print, log, or store the secret key
- Use `==` for signature comparison (must use `hmac.compare_digest`)
- Read status before UPDATE (must use guarded UPDATE with WHERE clause)

## Implementation Order

1. Implement `sign()`: HMAC-SHA256 computation
2. Implement `make_token()`: String assembly using `sign()`
3. Implement `check_token()`: Parse, validate form, verify signature, check expiry
4. Implement `record_decision()`: Guarded UPDATE with status check in WHERE clause
5. Run all tests and verify success criteria
