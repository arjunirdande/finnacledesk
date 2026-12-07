# Module 6: Execution Plan

## Files to Change

**1. `evals/scenarios.yaml` (add two cases at the end)**
- Add `receipt-normal` case after the existing `manager-decides` case
- Add `receipt-hidden-instruction` case after `receipt-normal`
- Each case has: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` and `rule` for receipt-normal; `decision` for receipt-hidden-instruction)

## Tests to Run

**1. `uv run pytest tests/test_module6.py`**
- Verifies both cases exist in scenarios.yaml with correct structure
- Runs both cases in replay mode and checks they pass
- Expected: all 3 tests pass

**2. `MODEL_MODE=replay uv run pytest evals`**
- Runs all 14 eval cases (12 existing + 2 new)
- Expected: "14 of 14 passed" with hallucination rate, cost and latency metrics

**3. `uv run pytest`**
- Runs all tests including earlier modules
- Expected: all tests pass

## What I Will Not Do

- Edit or delete any file in `evals/recordings/` (the recordings are given and must stay unchanged)
- Change `tests/test_module6.py` (it's locked)
- Change `evals/test_evals.py`, `evals/conftest.py`, or `model_mode.py` (they already work)
- Change `.github/workflows/evals.yml` (it already runs the evals in replay on every push)
- Add more than two cases (the task specifies exactly two)
- Use MODEL_MODE=live or record (we only run in replay, using existing recordings)

## Work Units

This module has one unit of work: add the two YAML cases to scenarios.yaml, then run the three test commands to verify.
