# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and retry decorator
- [x] Import `time` module at the top (already present)
- [x] Add the `@retry` decorator from tenacity above the function body, inside the existing `@traceable` decorator
- [x] Configure retry with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Record start time using `time.time()` at the beginning of the function

**Why:** The retry decorator automatically handles the retry loop and exponential backoff. We need to track start time before any retries to measure total duration.

### Step 2: Create Gemini client and make API call
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This follows the exact signature specified in the module rules. The client reads the API key from the environment, and the config wraps the system instruction as Gemini expects.

### Step 3: Extract response data
- [x] Extract reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** We use `hasattr()` and a conditional to safely handle empty responses per requirement Q1-A. Token counts come directly from Gemini's usage_metadata without any calculation or estimation.

### Step 4: Calculate duration and build return dict
- [x] Calculate total duration: `duration = time.time() - start_time`
- [x] Build the return dictionary with three keys: `reply`, `usage_metadata`, and `duration`
- [x] The `usage_metadata` dict maps our keys (`input_tokens`, `output_tokens`, `total_tokens`) to the extracted values

**Why:** Duration reflects the full time including retries per Q2-A. The return dict structure matches what `handler.py` expects and what the tests verify.

### Step 5: Add error handling with logging
- [x] Wrap steps 2-4 in a try-except block that catches all exceptions
- [x] In the except block: log the error with `logger.error()`, then raise `GeminiAPIError` with a brief message
- [x] The tenacity decorator will automatically retry on any exception until 3 attempts are exhausted

**Why:** The retry decorator needs exceptions to trigger retries (Q3-C). We log only when giving up per Q4-B. After 3 failed attempts, tenacity stops retrying and the exception propagates to our except block where we raise GeminiAPIError.

## Code Structure

The function body will follow this pattern:

```python
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...(docstring stays)..."""
    start_time = time.time()
    
    try:
        # Step 2: Create client and call API
        client = genai.Client(...)
        config = types.GenerateContentConfig(...)
        response = client.models.generate_content(...)
        
        # Step 3: Extract response data
        reply = ...
        input_tokens = ...
        output_tokens = ...
        total_tokens = ...
        
        # Step 4: Calculate duration and return
        duration = time.time() - start_time
        return {
            "reply": reply,
            "usage_metadata": {...},
            "duration": duration
        }
    
    except Exception as e:
        # Step 5: Log and raise GeminiAPIError
        logger.error(...)
        raise GeminiAPIError(...)
```

The `@retry` decorator goes between `@traceable` and `def call_gemini`.

## Verification After Each Step

- After Step 1: Code compiles, decorator syntax is correct
- After Step 2: Tests that check API parameters pass (`test_it_sends_the_question_and_the_instruction`)
- After Step 3: Tests for reply and tokens pass (`test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`)
- After Step 4: Duration test passes (`test_it_reports_how_long_the_call_took`)
- After Step 5: Retry tests pass (`test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`)
