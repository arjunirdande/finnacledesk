# Requirements Verification Questions - Module 1

## Question 1: Response Text Extraction
When Gemini returns a response, how should we handle the reply text if the response is empty or missing the `text` attribute?

A. Return empty string "" (this is what the docstring says)  
B. Raise GeminiAPIError  
C. Return a default message like "No response from Gemini"  
D. Other (please describe)

**Recommended:** A - The docstring specifies returning "" if there is no text, which matches the test expectations and allows the handler to decide how to present this to the user.

[Answer]:A

---

## Question 2: Duration Calculation
Should the `duration` field include only the final successful call time, or the total time including all retry attempts and wait periods?

A. Total time including all retries and waits (reflects true user wait time)  
B. Only the final successful call time  
C. Sum of all API call times, excluding waits  
D. Other (please describe)

**Recommended:** A - The user experiences the full wait including retries, so measuring total elapsed time from start to finish gives the most useful metric for monitoring and optimization.

[Answer]:A

---

## Question 3: Retry Trigger
Which exceptions should trigger a retry? The test uses `RuntimeError("503 The model is overloaded")` as an example.

A. All exceptions (broadest retry safety)  
B. Only HTTP-related exceptions (e.g., 503, 429, connection errors)  
C. Use tenacity without specifying exceptions (retries all by default)  
D. Other (please describe)

**Recommended:** C - The instructions say "try again" for failures, and tenacity retries all exceptions by default unless you specify `retry=retry_if_exception_type(...)`. This keeps the code simple and handles transient failures broadly.

[Answer]:C

---

## Question 4: Logging During Retries
Should we log each retry attempt for debugging, or keep logging minimal to avoid noise?

A. Log each attempt with attempt number  
B. Only log the final failure before raising GeminiAPIError  
C. No additional logging beyond what's in the existing files  
D. Other (please describe)

**Recommended:** B - The module already has logging configured. We should log when we give up (before raising GeminiAPIError) but not clutter logs during normal retries, since most transient failures resolve quickly.

[Answer]:B

---

## Assumptions

1. **API Key Validity:** We assume the GEMINI_API_KEY in `.env` is valid. Invalid keys will raise exceptions that trigger retries and eventually GeminiAPIError after 3 attempts.

2. **Response Structure:** We assume Gemini's response always has a `usage_metadata` object with `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds.

3. **System Instruction Format:** We assume the `system_instruction` parameter is passed as a string and should be provided to Gemini through `GenerateContentConfig(system_instruction=...)` exactly as given.

4. **Model Name:** We use `MODEL_NAME` from the module constants ("gemini-3.5-flash-lite") without validating it exists in Gemini's model list.

5. **Test Environment:** The tests mock `genai.Client`, so our implementation must use that exact class and call signature for the mocking to work.
