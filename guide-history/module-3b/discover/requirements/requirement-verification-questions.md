# Module 3b: Requirements Verification Questions

Please answer each question below. Mark your choice or fill in "Other" where offered.

---

## Q1: Staff ID Pattern Recognition

The guard must detect staff IDs like E012 or e012 (letter E followed by exactly 3 digits). Should the guard also refuse messages that mention staff IDs in other formats?

- **A) Only refuse E### or e### patterns (letter E + 3 digits)** ← Recommended: matches the task description and test expectations
- B) Also refuse patterns like EMP012, STAFF012, etc.
- C) Use a database lookup to validate if the ID exists before refusing
- D) Other (please describe)

**Why A:** The task and tests specify "E012 or e012", suggesting a simple pattern match is sufficient.

[Answer]: A

---

## Q2: Guard Refusal Message Wording

When the guard refuses a message about another employee's claims, what should the title and reason say?

- A) Technical: "Access Denied" / "You can only view your own claims"
- **B) Plain language: "Not allowed" / "You can only ask about your own expense claims, not other employees'"** ← Recommended: matches the "plain words for the employee" instruction
- C) Formal: "Unauthorized Request" / "Policy restricts queries to personal data only"
- D) Other (please describe)

**Why B:** The task says "in plain words for the employee", and this is clearest for someone learning the system.

[Answer]: A

---

## Q3: LangGraph State Structure

What fields should the agent's state TypedDict contain?

- **A) conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)** ← Recommended: covers all return requirements
- B) Only conversation and reply, calculate the rest at the end
- C) Add a "max_calls_reached" flag for the routing edge
- D) Other (please describe)

**Why A:** The return dict needs reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results. Tracking them in state makes it straightforward to build the return value.

[Answer]: A

---

## Q4: Routing Edge Logic

After a model step that requests tools, when should the edge route to END instead of the tool step?

- A) Only when ai_calls >= MAX_AI_CALLS (4)
- B) When ai_calls >= MAX_AI_CALLS or no tool calls were made
- **C) When ai_calls >= MAX_AI_CALLS, or the model's reply has text instead of tool calls** ← Recommended: handles both the limit and a natural answer
- D) Other (please describe)

**Why C:** The agent ends when it has an answer (the model returns text) or hits the limit. If the model asks for tools but we're at the limit, we stop without calling them.

[Answer]: C

---

## Q5: Tool Call Error Handling

If a tool call fails (raises an exception), should the agent:

- A) Stop immediately and return an error
- **B) Pass the error back to the model in tool_reply() so it can explain the problem or try another approach** ← Recommended: matches how `tool_reply()` is designed (it accepts Exception)
- C) Retry the tool call up to 3 times
- D) Other (please describe)

**Why B:** `model_tools.tool_reply()` already handles exceptions in its signature. The model can then give a meaningful answer like "I couldn't retrieve your claims right now."

[Answer]: B

---

## Q6: Timing and Token Tracking

Should the agent track elapsed time for each step, or only total time?

- A) Track each step's time in the step objects (ai_step and tool_step already accept seconds)
- **B) Track each step's time, as ai_step() and tool_step() already include a seconds parameter** ← Recommended: the helpers expect it
- C) Only track total time for the whole agent run
- D) Other (please describe)

**Why B:** The existing `ai_step()` and `tool_step()` functions already have a `seconds` parameter, so we should use it.

[Answer]: B

---

## Assumptions

1. **LangGraph version:** 1.2.16 is pinned in pyproject.toml and is the correct version (I will check PyPI if concerned).

2. **Conversation starts with user message:** The agent initializes the conversation as `[types.Content(role="user", parts=[types.Part(text=text)])]`.

3. **Model returns Content objects:** `call_model()` returns a dict with a "content" key (the model's Content) that must be appended to the conversation for the next call.

4. **Tool results format:** Each tool result in the returned list should be `{"name": tool_name, "data": tool_return_value}`.

5. **No conversation memory:** This module does not implement conversation history across multiple messages; each call to `agent.answer()` is independent.

6. **Case-insensitive ID matching:** The guard should detect both "E012" and "e012" as the same ID.

---

Please fill in your answers above, and I'll proceed to write the requirements document.
