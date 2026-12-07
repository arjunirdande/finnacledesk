# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

Enable the manager to decide claims marked for review by clicking Approve or Reject links that cannot be forged, altered, or used more than once.

## Functional Requirements

### FR1: Generate signed tokens
The system creates tokens in the form `claim_id.decision.expiry.signature`, where the signature is HMAC-SHA256 (64 hexadecimal characters) of the first three parts joined by dots, computed with a secret key.

**Test**: Call `make_token("EXP-0035", "approve", 1800172800, key)` and verify the token starts with "EXP-0035.approve.1800172800." followed by 64 hex characters. Verify the signature matches the expected HMAC-SHA256 value.

### FR2: Validate token signatures and expiry
The system checks that a token has the correct form (claim ID like EXP-0035, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters), that the signature matches when computed with the secret key, and that the current time is before the expiry timestamp.

**Test**: A correctly signed token with future expiry returns ("ok", claim_id, decision). A token with any character changed, wrong form, different key, or current time at or after expiry returns ("invalid", "", "") or ("expired", claim_id, decision).

### FR3: Record the first decision only
When a manager clicks a link, the system records the decision only if the claim's status is still "manager_review". A second click on any link for the same claim changes nothing, even if both clicks arrive at the same moment.

**Test**: The first call to `record_decision(conn, "EXP-0035", "approved")` returns True and updates the claim's status to "approved" and decided_by to "manager". A second call with any status returns False and changes nothing.

## Guardrails

### G1: Links cannot be forged
Each link carries an HMAC-SHA256 signature. Changing any part of the token (claim ID, decision, or expiry) breaks the signature. The signature is verified before any action is taken.

**Enforcement**: The `check_token()` function computes the HMAC-SHA256 of the payload and compares it with the token's signature using `hmac.compare_digest()` (timing-safe comparison). If they don't match, the outcome is "invalid" and no claim ID or decision is returned.

### G2: Timing attacks cannot reveal signature information
Signature comparison uses constant-time comparison so that the time taken does not reveal how many characters of a forged signature were correct.

**Enforcement**: The `check_token()` function uses `hmac.compare_digest()` instead of `==` to compare signatures. This function takes the same amount of time regardless of where the strings differ.

### G3: Only the first decision counts
Two simultaneous clicks on different links for the same claim (for example, Approve and Reject opened in two browser tabs and both Confirm buttons pressed at the same instant) result in only one decision being recorded. The second click changes nothing.

**Enforcement**: The `record_decision()` function uses a guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes the status check, so the UPDATE succeeds (rowcount = 1) only if the claim is still waiting. The database guarantees this is atomic: only one of two simultaneous UPDATEs can succeed.

### G4: The secret key never leaves the system
The signing key is stored in `data/approval.key`, which is in `.gitignore`, and is never printed, logged, or committed.

**Enforcement**: The key is loaded only inside `approvals.py` and passed to the functions in `links.py`. The functions in `links.py` use the key only for HMAC computation and never print, log, or store it.

## Summary

This module implements cryptographic link signing (HMAC-SHA256) to prevent forgery and uses a database-level atomic operation (guarded UPDATE) to ensure only the first decision is recorded, even under concurrent access. The tests verify signature generation, validation of form and signature, expiry handling, timing-safe comparison, and the first-click-wins behavior.
