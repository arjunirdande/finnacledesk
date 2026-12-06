# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add a Pydantic input model `GetMyExpenseClaimsInput` with no fields (to enforce zero inputs)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes a `ctx: Context` parameter
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises an error if `asker_id` is None
  - Reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts the filtered claims by `expense_date` (newest first)
  - Returns the claims as a JSON string
- Write a clear docstring for the AI model describing inputs (none), outputs (JSON list with 8 fields), and field formats

**Why this file:** It's the MCP server where all tools live. The existing `search_handbook` tool is the pattern to follow.

## Files Not Changing

- `tests/test_module3a.py` - locked test file, do not modify
- `mcp_runtime.py` - already passes `asker_id` in meta correctly
- `data/expense_claims.csv` - data file, read-only
- `data/employees.csv` - not needed for this tool
- All other application files

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** - runs all 7 automated tests
2. **`uv run tools_check.py --as E017`** - manual check that E017 sees only EXP-0033
3. **`uv run tools_check.py --as E012`** - manual check that E012 sees both claims in correct order
4. **`uv run check.py`** - ensures the system still works end-to-end

## What We Will Not Do

- **No changes to the chat handler** - this is part 3a only; part 3b adds the agent logic
- **No validation of employee existence** - unknown employees get an empty list, which is simpler and more robust
- **No caching** - reading the CSV fresh each time keeps the code simple
- **No pagination** - the dataset is small enough to return all claims at once
- **No additional test files** - the locked test file covers all requirements

## Implementation Steps (one unit of work)

1. Add the empty input model
2. Add the tool function with proper signature
3. Read asker_id from meta and validate it exists
4. Read and parse the CSV file
5. Filter claims by employee_id
6. Sort by expense_date descending
7. Return as JSON string
8. Run all four test commands

This is one small, focused change to one file.
