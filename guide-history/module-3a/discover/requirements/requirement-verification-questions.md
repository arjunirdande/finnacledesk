# Requirements Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no claims (for example, a new hire or someone who hasn't submitted any), what should the tool return?

**Options:**
- A. An empty JSON list `[]`
- B. A JSON object with a message like `{"claims": [], "message": "No claims found"}`
- C. An error that says "No claims found for this employee"
- D. Other (please describe)

**Recommended:** A
**Why:** An empty list is simplest and matches how the test file expects results (it iterates over the returned list). The model can interpret an empty list naturally.

[Answer]:A

---

## Question 2: Unknown employee handling
When the asker_id is not in `employees.csv` (for example, "E999"), what should happen?

**Options:**
- A. Return an empty list `[]` (treat them like an employee with no claims)
- B. Raise an error that says "Unknown employee"
- C. Log a warning but return an empty list
- D. Other (please describe)

**Recommended:** A
**Why:** The test file explicitly checks this case (`test_an_unknown_employee_gets_no_claims`) and expects an empty list. This is also more robust: if the employee file is out of sync with real users, the tool still works.

[Answer]:A

---

## Question 3: CSV reading approach
How should the tool read `data/expense_claims.csv`?

**Options:**
- A. Read and parse the CSV fresh on every call using Python's `csv` module
- B. Load the CSV once at server startup and cache it in memory
- C. Use pandas to read the CSV (add pandas to dependencies)
- D. Other (please describe)

**Recommended:** A
**Why:** The file is small (6 claims in the sample), so reading it each time is fast and simple. This also means new claims appear immediately without restarting the server. The standard library `csv.DictReader` is perfect for this. Pandas adds unnecessary weight.

[Answer]:A

---

## Question 4: Date sorting
The claims must come back "newest first" by which date field?

**Options:**
- A. By `submitted_on` (when the employee submitted the claim)
- B. By `expense_date` (when the expense actually happened)
- C. By `claim_id` (assuming higher IDs are newer)
- D. Other (please describe)

**Recommended:** A
**Why:** From an employee's view, they care about submission order: "What did I submit most recently?" The test file checks that E012's claims come back as EXP-0031 then EXP-0027, and looking at the CSV, EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21, confirming it's sorted by `submitted_on`.

[Answer]:B

---

## Question 5: Error message wording
When a call comes with no `asker_id` in the meta, what should the error message say?

**Options:**
- A. "Missing asker_id in request meta"
- B. "Cannot determine who is asking"
- C. "This tool requires an authenticated user"
- D. Other (please describe)

**Recommended:** B
**Why:** It's clearer to a person reading logs, and the test file checks that the word "asker" appears in the message (lowercase), which all these options satisfy. Option B is the most user-focused.

[Answer]:B

---

## Assumptions

I'm assuming:

1. **The CSV format is stable:** The columns in `expense_claims.csv` won't change during this module. If they do, the tool will break, but that's acceptable for a learning project.

2. **All amounts are in rupees:** The CSV has no currency column, so I'll document in the tool description that amounts are in rupees (Indian currency, matching the company's location).

3. **The status field can be any string:** I see "approved" and "pending" in the sample. The tool will return whatever string is there; it won't validate status values.

4. **Empty fields are allowed:** Some claims have an empty `decided_by` field (pending claims). The tool will return these as empty strings in the JSON.

5. **No pagination needed:** With only a handful of claims per employee in this dataset, returning all claims at once is fine. A real system would add pagination, but that's outside this module's scope.

Please fill in your answers and I'll write the requirements document.
