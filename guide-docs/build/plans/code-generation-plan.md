# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Convert payload string to UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, msg_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal (`.hexdigest()`)

### Step 2: Implement make_token()
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Step 3: Implement check_token()
- [x] Split the token by dots into parts
- [x] Check the token has exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, signature from parts
- [x] Validate the form:
  - [x] Claim ID matches pattern `EXP-\d+` (starts with "EXP-" followed by digits)
  - [x] Decision is either "approve" or "reject"
  - [x] Expiry is all digits (can be converted to int)
  - [x] Signature is exactly 64 lowercase hexadecimal characters
- [x] If form validation fails, return `("invalid", "", "")`
- [x] Convert expiry_str to int
- [x] Check if expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Compute expected signature: `sign(f"{claim_id}.{decision}.{expiry}", key)`
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 4: Implement record_decision()
- [x] Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor result and check `cursor.rowcount`
- [x] Return `True` if `rowcount == 1` (first click), `False` if `rowcount == 0` (already decided)

### Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all project tests pass
- [x] Run `uv run check.py` and verify code quality checks pass

### Step 6: Manual testing
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link and run `uv run approvals.py decide "<link>"`
- [x] Verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Key Implementation Requirements

- **Use `hmac.compare_digest()` for signature comparison** (Step 3): This prevents timing attacks by taking constant time regardless of where strings differ.
- **Use guarded UPDATE with status check in WHERE clause** (Step 4): This ensures atomicity—only one of two simultaneous clicks can succeed.
- **No commit in record_decision()** (Step 4): The caller (`approvals.py`) manages the transaction.
- **Return correct tuple formats** (Step 3): Invalid returns `("invalid", "", "")`, expired returns `("expired", claim_id, decision)`, valid returns `("ok", claim_id, decision)`.
