# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Import the `csv` module and `Path` from `pathlib` at the top of `finnacle_mcp_server/server.py` (needed to read the CSV file)

- [x] **Step 2:** Define `GetMyExpenseClaimsInput` as an empty Pydantic `BaseModel` class (this enforces that the tool accepts zero inputs)

- [x] **Step 3:** Write the `@mcp.tool()` decorated function signature for `get_my_expense_claims(ctx: Context) -> str` with no input parameters except context

- [x] **Step 4:** Write the docstring describing what the tool returns: a JSON list of expense claims with 8 fields (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees, status, decided_by, submitted_on as YYYY-MM-DD), and that it takes no input

- [x] **Step 5:** Inside the function, read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)` and raise a `ValueError` with message "Cannot determine who is asking" if it's None

- [x] **Step 6:** Log the call with `logger.info()` showing the tool name and asker_id (logging to stderr only)

- [x] **Step 7:** Open and read `data/expense_claims.csv` using `csv.DictReader`, filter rows where `employee_id == asker_id`, and collect them into a list

- [x] **Step 8:** Sort the filtered claims by `expense_date` in descending order (newest first) using `sorted()` with a key function and `reverse=True`

- [x] **Step 9:** Return the sorted claims as a JSON string using `json.dumps()` with `ensure_ascii=False`

- [x] **Step 10:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 11:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [x] **Step 12:** Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 then EXP-0027

- [x] **Step 13:** Run `uv run check.py` and verify every check passes

## Notes

- Follow the pattern of the existing `search_handbook` tool for structure and style
- Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to find the CSV file relative to the server module
- The CSV's `expense_date` field is already in YYYY-MM-DD format, so no date parsing is needed
- Empty fields in the CSV (like `decided_by` for pending claims) will come through as empty strings, which is correct
