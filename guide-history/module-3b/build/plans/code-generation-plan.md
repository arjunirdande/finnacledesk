# Module 3b: Code Generation Plan

## guard.py

- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `\b[Ee]\d{3}\b`
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall()` to extract all staff IDs from the text
  - [x] Convert asker_id to uppercase for comparison
  - [x] For each found ID, compare it (uppercase) to the asker's ID
  - [x] If any ID doesn't match, return `{"title": "Access Denied", "reason": "You can only view your own claims"}`
  - [x] If all IDs match the asker (or no IDs found), return `None`

## agent.py

- [x] Import required modules: `time`, `typing.TypedDict`, `langgraph.graph.StateGraph`, `langgraph.graph.END`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `google.genai.types` (already imported, keep it)
- [x] Define `AgentState(TypedDict)` with fields:
  - [x] `conversation: list` (list of Content objects)
  - [x] `steps: list` (list of step dicts)
  - [x] `ai_calls: int` (count of AI calls made)
  - [x] `input_tokens: int` (sum of input tokens)
  - [x] `output_tokens: int` (sum of output tokens)
  - [x] `total_tokens: int` (sum of total tokens)
  - [x] `tool_results: list` (list of {"name": str, "data": any})
  - [x] `reply: str` (final answer text)

### model_step function

- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get `session` from state (wait, session needs to be passed differently - see note below)
- [x] Call `tools = await list_tools(session)`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state for the routing edge to check
- [x] Return updated state

### tool_step function

- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the tool calls from the last model reply (stored in state or extracted from conversation)
- [x] For each tool call:
  - [x] Record start time with `time.time()`
  - [x] Try to call `result = await call_tool(session, call.name, call.args, asker_id)`
  - [x] Catch exceptions and store them as `result` (Exception object)
  - [x] Record elapsed time
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `tool_step(call.name, result, elapsed)` to `state["steps"]`
  - [x] Collect `(call, result)` tuples for tool_reply
- [x] Call `tool_message = tool_reply(calls_and_results)`
- [x] Append `tool_message` to `state["conversation"]`
- [x] Return updated state

### route_after_model function

- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last tool_calls from state (stored during model_step)
- [x] If tool_calls is empty (model returned text only), return `END`
- [x] Otherwise return `"tool_step"`

### answer function

- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Initialize state dict with:
  - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] `steps` = `[]`
  - [x] `ai_calls` = 0
  - [x] All token counts = 0
  - [x] `tool_results` = `[]`
  - [x] `reply` = `""`
  - [x] Store `session` and `asker_id` in state (for the step functions to access)
- [x] Create `StateGraph(AgentState)` - wait, we need to handle the session parameter differently
- [x] Add nodes: `graph.add_node("model_step", model_step)`, `graph.add_node("tool_step", tool_step)`
- [x] Add edges: `graph.add_edge("tool_step", "model_step")` (tool always goes back to model)
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(state)`
- [x] Return dict with: `reply`, `steps`, `ai_calls`, token counts, `tool_results`

### Note: Session and asker_id passing

- [x] **Problem:** LangGraph nodes can only receive state, but we need `session` and `asker_id` in both steps.
- [x] **Solution:** Add `session` and `asker_id` to the AgentState TypedDict (they won't be in the return value, just used internally). OR use closures (define model_step and tool_step inside answer() where they can access session and asker_id).
- [x] **Decision:** Use closures for cleaner code. Define model_step and tool_step as nested functions inside answer().

### Revised structure with closures

- [x] In `answer()`, define `model_step(state)` and `tool_step(state)` as nested async functions
- [x] These functions close over `session` and `asker_id` from the outer scope
- [x] `route_after_model` also defined inside `answer()` as a nested function
- [x] Store `tool_calls` from model result in state so router can check it

## Testing

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run the three manual success criteria commands with ask.py
- [x] Run `uv run check.py` and confirm all lines pass
