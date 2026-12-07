# G.U.I.D.E. State: Module 5

**Current stage:** Finish
**Completed stages:** Start, Requirements, Execution plan, Code generation plan, Code and test run

## Module 5: Manager approval links

The manager decides claims marked for review in Module 4 by opening Approve or Reject links and pressing Confirm. Each link carries an HMAC-SHA256 signature that prevents forgery. Only the first decision counts, enforced by a guarded UPDATE.

**Deliverable:** Four functions in `links.py` (sign, make_token, check_token, record_decision)

## Implementation Summary

All four functions implemented in `links.py`:
- `sign()`: HMAC-SHA256 computation returning 64 hex characters
- `make_token()`: Token assembly with signature
- `check_token()`: Form validation, signature verification with `hmac.compare_digest()`, expiry check
- `record_decision()`: Guarded UPDATE with status check in WHERE clause for atomic first-click-wins

All tests pass:
- Module 5 tests: 9 passed
- All project tests: 59 passed
- Code quality: 9/9 checks passed
- Manual testing: Approve link works once, second click changes nothing
