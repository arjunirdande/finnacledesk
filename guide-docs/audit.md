# Module 6 Audit Trail

## Start, 2026-12-07T12:51:12Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code and project structure
**Decision:** Starting Module 6 from the beginning

## Start, 2026-12-07T12:53:19Z
**Student said:** "Approved"
**Done:** Moving to Requirements stage
**Decision:** Approved to proceed with requirements questions

## Requirements, 2026-12-07T12:54:44Z
**Student said:** "approved"
**Done:** Wrote requirements verification questions
**Decision:** Approved to proceed with recommended answers (A for all questions)

## Requirements, 2026-12-07T12:55:33Z
**Student said:** "Appproved"
**Done:** Wrote requirements.md with goal, 5 functional requirements, 4 guardrails, success criteria
**Decision:** Approved requirements; moving to Execution Plan

## Execution Plan, 2026-12-07T12:56:15Z
**Student said:** "Approvevd"
**Done:** Wrote execution-plan.md listing one file to change, three tests to run, what not to do
**Decision:** Approved execution plan; moving to Code Generation Plan

## Code Generation Plan, 2026-12-07T12:56:59Z
**Student said:** "Approved"
**Done:** Wrote code-generation-plan.md with 7 steps including exact YAML structure for both cases
**Decision:** Approved code generation plan; moving to Code and Test Run

## Code and Test Run, 2026-12-07T13:02:03Z
**Student said:** "Approved , move to next step"
**Done:** Added two cases to scenarios.yaml; ran all three test commands; wrote test report with real quoted output
**Decision:** Approved code and test run; moving to Finish

## Finish, 2026-12-07T13:02:18Z
**Module complete:** Added `receipt-normal` and `receipt-hidden-instruction` cases to `evals/scenarios.yaml`. Both cases pass in replay mode. All 14 eval cases now pass (0% hallucination rate), and all 62 tests pass including earlier modules.

**Files changed:** `evals/scenarios.yaml` only (added 2 cases)

**Tests verified:**
- `uv run pytest tests/test_module6.py`: 3 passed
- `MODEL_MODE=replay uv run pytest evals`: 14 of 14 passed
- `uv run pytest`: 62 passed

**Deliverable:** Two eval cases that prove the desk still works correctly after changes, running in replay mode on GitHub without needing an API key.
