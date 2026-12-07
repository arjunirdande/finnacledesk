# Audit Trail: Module 4

## Start, 2026-12-06T15:58:48Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, tests, checklist and module prompt.
**Decision:** Starting Module 4 from the beginning; created guide-docs structure.

## Requirements, 2026-12-06T16:05:39Z
**Student said:** "answered all the question  then do next thing"
**Done:** Questions answered, all as recommended.
**Decision:** Proceeding to write requirements.md.

## Requirements approval, 2026-12-06T16:06:41Z
**Student said:** "do the execution plan"
**Done:** Requirements.md written and checked against checklist (all items PASS).
**Decision:** Requirements approved; proceeding to execution plan.

## Execution plan approval, 2026-12-06T16:08:12Z
**Student said:** "Approved"
**Done:** Execution plan written and checked against checklist (all items PASS).
**Decision:** Execution plan approved; proceeding to code generation plan.

## Code generation plan approval, 2026-12-06T16:11:56Z
**Student said:** "Approved"
**Done:** Code generation plan written and checked against checklist (all items PASS).
**Decision:** Code generation plan approved; proceeding to implement the code.

## Code and test run approval, 2026-12-06T16:18:40Z
**Student said:** "Approved"
**Done:** Implemented decide_claim() with all 7 steps ticked off. Tests pass: 11/11 module 4 tests, 43/43 all tests, RC-14 approved (AUTO-001), check.py 8/8 passed.
**Decision:** Code and test run approved; proceeding to Finish stage.

## Finish, 2026-12-06T16:18:52Z
**Module 4 Complete: decide_claim() in claim_rules.py**

**What was built:**
- `decide_claim()` function with three rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), FIN-008 (duplicate detection)
- Pure Python function: no AI calls, no files, no database, no clock access
- Efficient duplicate detection using a set of (normalized_vendor, date) pairs built once
- Decision logic: duplicates refused (FIN-008), late claims refused (FIN-003), unclear cases to manager review, all pass = approved (AUTO-001)
- Transparent checks with descriptive "checked" messages showing what was compared

**Tests passed:**
- Module 4: 11/11 tests in 0.45s
- All tests: 43/43 in 85.21s
- End-to-end: RC-14 filed and approved (AUTO-001) with all 6 checks passing
- Code quality: check.py 8/8 passed

**Files changed:**
- claim_rules.py (113 lines added to decide_claim function)

**What this achieves:**
The desk now decides claims in code, not by asking the AI. A model can be fooled by text on a receipt ("pre-approved", "pay now"), but code that runs the three rules on facts can't be talked into anything. This makes the system safe to trust with money: the decision logic is transparent, testable, and deterministic.

**Potential enhancement (not built):**
Add a function to format the checks as a plain English explanation for the employee, e.g., "Your claim passed the meal limit for grade 3 (₹1,800 ≤ ₹2,500), was submitted within 30 days (1 day old), and is not a duplicate."
