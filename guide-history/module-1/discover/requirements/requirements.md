# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini()` to reliably communicate with Google's Gemini AI model, handling transient failures through retries and accurately reporting token usage for cost tracking.

## Functional Requirements

### FR1: Send Question to Gemini
The function must create a Gemini client using the API key from the environment (`GEMINI_API_KEY`), then call `client.models.generate_content()` with:
- The model name from `MODEL_NAME` constant
- The user's message text as `contents`
- A system instruction wrapped in `types.GenerateContentConfig(system_instruction=...)`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, message text, and system instruction are passed to Gemini.

### FR2: Return Response with Accurate Token Counts
The function must return a dictionary containing:
- `reply`: The text from Gemini's response, or empty string `""` if no text is present
- `usage_metadata`: A dict with `input_tokens`, `output_tokens`, `total_tokens` read directly from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: Time in seconds (float) for the entire operation including any retries and waits

**Test:** `test_it_returns_the_answer` checks the reply text, `test_it_returns_the_real_token_counts` validates token counts match Gemini's response exactly, and `test_it_reports_how_long_the_call_took` confirms duration is a non-negative number.

### FR3: Retry Failed Calls with Exponential Backoff
When a call to Gemini fails (any exception), the function must retry up to 3 attempts total, waiting progressively longer between attempts (1-4 seconds, exponentially increasing). After 3 failed attempts, raise `GeminiAPIError` with a brief error message.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds on the second attempt. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising `GeminiAPIError`.

## Non-Functional Requirements

### NFR1: Integration with LangSmith Tracing
The existing `@traceable` decorator above the function must remain unchanged. It automatically sends call metadata to LangSmith for observability and cost tracking, using the token counts from the returned `usage_metadata`.

**Test:** Manual verification through LangSmith dashboard (not automated in this module).

### NFR2: Performance
Typical successful calls should complete in under 5 seconds (excluding Gemini's own response time). The retry mechanism adds 1-4 seconds per retry attempt.

**Test:** `test_it_reports_how_long_the_call_took` indirectly validates timing is tracked.

## Guardrails

### G1: API Key Security
The API key must be read from the environment only via `os.getenv("GEMINI_API_KEY")`. It must never be:
- Logged to console or files
- Included in error messages
- Written to any persistent storage
- Printed in test output

**Enforcement:** The key check at Finish stage scans staged files for key patterns. The code uses `os.getenv()` exclusively, with no print or log statements containing the key.

### G2: Never Fabricate Token Counts
Token counts must be read directly from Gemini's `usage_metadata` in every successful response. The code must never estimate, calculate, or return hardcoded token values, as these drive LangSmith's cost tracking.

**Enforcement:** `test_it_returns_the_real_token_counts` checks that returned counts match the exact values from Gemini's response object.

### G3: Fail Safely After Exhausting Retries
After 3 failed attempts, the function must raise `GeminiAPIError`, which `handler.py` catches and converts to a user-friendly message. The function must not continue retrying indefinitely or silently swallow errors.

**Enforcement:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised and exactly 3 attempts occur.

## Out of Scope
- Conversation history (Module 3)
- Image handling in Gemini calls (Module 2 handles image rejection at handler level)
- Streaming responses
- Custom retry strategies beyond the specified exponential backoff
- Error classification (all exceptions trigger retry)
