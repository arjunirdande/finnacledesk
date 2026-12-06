# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a secure tool to the MCP server that lets employees view their own expense claims. The tool must enforce a critical security rule: an employee can only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Return employee's own claims only
The `get_my_expense_claims` tool returns all expense claims belonging to the employee who is asking, reading from `data/expense_claims.csv`. The tool identifies who is asking from `ctx.request_context.meta.asker_id`, which the desk sets. The AI model never sees or controls this value.

**Test:** Call the tool as E017; verify it returns only EXP-0033 (E017's one claim). Call as E012; verify it returns only EXP-0031 and EXP-0027 (E012's two claims).

### FR2: Sort claims newest first
Claims are sorted by `expense_date` (when the expense actually happened), with the most recent expense first.

**Test:** Call the tool as E012; verify the claims come back in order EXP-0031 (expense_date 2026-12-02), then EXP-0027 (expense_date 2026-11-20).

### FR3: Return complete claim data
Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are formatted as YYYY-MM-DD. Amounts are in rupees (integer values). Empty fields (like `decided_by` for pending claims) appear as empty strings.

**Test:** Call the tool as E017; verify the returned claim has all eight fields and `expense_date` is formatted as "2026-12-07".

### FR4: No input parameters
The tool accepts zero inputs. The Pydantic input model has no fields. This prevents the AI model from requesting another employee's claims.

**Test:** Inspect the tool's schema; verify the `properties` field is empty or absent.

### FR5: Fail without asker
If `asker_id` is missing from the request meta, the tool raises an error with the message "Cannot determine who is asking".

**Test:** Call the tool with no meta; verify it fails with `isError=True` and the error message contains "asker".

### FR6: Handle edge cases gracefully
- If the employee has no claims, return an empty list `[]`.
- If the employee ID is not in `employees.csv`, return an empty list `[]`.

**Test:** Call the tool as E999 (unknown employee); verify it returns an empty list.

## Guardrails

### G1: Asker identity comes from the system, never from the model
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this value in `mcp_runtime.py` before calling the tool. The AI model only writes the tool's arguments, which are always empty for this tool.

**How enforced:** The tool has no input parameters. The code reads `asker_id` directly from the context meta, which the model cannot access or modify.

**Test:** The input schema has no properties. A manual code review confirms `asker_id` is read from meta, not from arguments.

### G2: No logging to standard output
The MCP server communicates with the desk over standard output using JSON-RPC. Any print statement breaks the connection. All logging goes to standard error only, using Python's `logging` module.

**How enforced:** Use `logger.info()` or `logger.error()`, never `print()`.

**Test:** Code review confirms no `print()` statements. The tool runs successfully in tests without connection errors.

## Non-Requirements

- **No validation of employee existence:** The tool doesn't check if the employee is in `employees.csv`. Unknown employees simply get an empty list.
- **No pagination:** All claims are returned at once. With a small dataset, this is acceptable.
- **No caching:** The CSV is read fresh on every call. For 6 claims, this is fast enough.
- **No filtering by status or date:** The tool returns all claims. Filtering can be added later if the model needs it.

## Testing Summary

All requirements will be verified by:
1. `uv run pytest tests/test_module3a.py` - automated tests for all functional requirements and guardrails
2. `uv run tools_check.py --as E017` - manual check that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - manual check that E012 sees only their two claims in correct order
4. `uv run check.py` - system-wide checks still pass
