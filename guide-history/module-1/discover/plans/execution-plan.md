# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** The function raises `NotImplementedError`. All imports, constants (`MODEL_NAME`), the `GeminiAPIError` exception class, and the `@traceable` decorator are already in place.

**Changes needed:**
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with model, contents, and config parameters
- Extract the reply text (or "" if empty) and token counts from the response's `usage_metadata`
- Wrap the call in tenacity retry logic with `@retry` decorator: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Track total duration from start to finish including retries
- Raise `GeminiAPIError` with a brief message if all 3 attempts fail
- Log an error message before raising `GeminiAPIError`

**Lines affected:** Approximately lines 32-42 (the function body)

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - Validates reply text is returned
- `test_it_returns_the_real_token_counts` - Checks token counts match response
- `test_it_sends_the_question_and_the_instruction` - Verifies correct parameters sent to Gemini
- `test_it_reports_how_long_the_call_took` - Confirms duration is tracked
- `test_a_failure_is_retried` - Validates retry on single failure
- `test_it_gives_up_after_three_attempts` - Confirms 3 attempts max then raises error
- `test_live_gemini_answers` - Live test (skipped unless RUN_LIVE=1)

## Verification Steps

After implementation, run these in order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except the live test (skipped)
   
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with reply text and usage showing real token counts > 0

3. **Full system check:** `uv run check.py`
   - Expected: All 7 checks pass (Environment, Chat Page, Employees Endpoint, Chat Endpoint, Gemini API, LangSmith Tracing, Handler Function)

## What We Will NOT Do

- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`)
- Add conversation history handling (Module 3)
- Handle images in the Gemini call (images are rejected at handler level)
- Implement streaming responses
- Add custom error classification or retry strategies beyond the specified exponential backoff
- Modify the `@traceable` decorator or its parameters
- Change library versions in `pyproject.toml`
- Add extra logging beyond the final failure message
