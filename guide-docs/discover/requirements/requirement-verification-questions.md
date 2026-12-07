# Requirements Verification Questions: Module 5

## Questions

### Q1: What should happen if a token's expiry time exactly equals the current time?

**A.** Treat it as expired (refuse it)  
**B.** Treat it as still valid (allow it)  
**C.** Return a special "boundary" outcome  
**D.** Other (please describe)

**Recommended: A** - The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning when now equals expiry, the token is expired.

[Answer]: A

### Q2: When check_token finds an invalid token, what should it return for claim_id and decision?

**A.** Empty strings for both  
**B.** The claim_id and decision from the token, even though it's invalid  
**C.** None for both  
**D.** Other (please describe)

**Recommended: A** - The docstring says "For 'invalid', return '' for claim_id and decision" and the test verifies this.

[Answer]: A

### Q3: What outcome should check_token return for an expired token?

**A.** "invalid" with empty claim_id and decision  
**B.** "expired" with the claim_id and decision from the token  
**C.** "expired" with empty claim_id and decision  
**D.** Other (please describe)

**Recommended: B** - The test shows `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")` for an expired token, so we return the claim and decision even though it's expired.

[Answer]: B

### Q4: Should record_decision call conn.commit()?

**A.** Yes, it should commit immediately  
**B.** No, the caller manages the transaction  
**C.** Only if the update succeeds  
**D.** Other (please describe)

**Recommended: B** - The docstring says "Don't commit: approvals.py runs this inside its own transaction" and the rules confirm this.

[Answer]: B

### Q5: How should signatures be compared?

**A.** Using == operator  
**B.** Using hmac.compare_digest()  
**C.** Using a custom timing-safe function  
**D.** Other (please describe)

**Recommended: B** - The rules explicitly state "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right."

[Answer]: B

## Assumptions

Based on reading the given files and tests, I am assuming:

1. **Token format is fixed**: The token format `claim_id.decision.expiry.signature` is exactly as documented in `approvals.py` and `links.py`. The claim ID follows the pattern `EXP-\d+`, the decision is either "approve" or "reject", the expiry is Unix timestamp (seconds since 1970, UTC) as digits, and the signature is 64 lowercase hexadecimal characters.

2. **HMAC-SHA256 implementation**: Python's standard `hmac.hmac(key, msg, hashlib.sha256)` or `hmac.new(key, msg, hashlib.sha256)` will produce the correct signature, with the message being the UTF-8 encoding of the first three token parts joined by dots.

3. **Signature comparison timing**: Using `hmac.compare_digest()` for signature comparison prevents timing attacks by taking constant time regardless of where strings differ.

4. **Database transaction ownership**: The `record_decision()` function does not call `conn.commit()` because `approvals.py` manages the transaction (as seen in `decide()` where it calls `BEGIN IMMEDIATE`, then `COMMIT` or `ROLLBACK`).

5. **Guarded UPDATE means atomic first-click-wins**: The UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'` atomically checks and updates in one operation. If two clicks happen at the same moment, the database ensures only one UPDATE succeeds (returns rowcount=1); the other gets rowcount=0.

6. **No validation needed in record_decision**: The claim_id and new_status values passed to `record_decision()` have already been validated by `check_token()` before this function is called, so I don't need to validate them again.

7. **Expiry check is inclusive**: A token expires when `now >= expires_at` (the token is refused when now equals or exceeds the expiry timestamp).

All assumptions are based on the given files, test expectations, and the rules you provided.
