# Module 3b: Execution Plan

## Files to Change (in order)

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.
**How:** Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the text. Compare each (case-insensitive) to `asker_id`. If any ID doesn't match the asker's, return `{"title": "Access Denied", "reason": "You can only view your own claims"}`. Otherwise return `None`.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.
**How:**
- Define `AgentState` TypedDict with: `conversation` (list of Content), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str).
- Create two nodes:
  - `model_step`: calls `list_tools(session)`, then `call_model(state["conversation"], tools)`, appends the model's Content to conversation, increments `ai_calls`, adds tokens, appends `ai_step()` to steps, and sets `reply` if the model returned text.
  - `tool_step`: for each tool call in the last model reply, calls `call_tool(session, name, args, asker_id)` (catching exceptions), appends tool results to `tool_results`, appends `tool_step()` to steps, and appends `tool_reply()` to conversation.
- Create a conditional edge `route_after_model`: if `ai_calls >= MAX_AI_CALLS` or the model returned text (not tool calls), route to END; otherwise route to `tool_step`.
- Build the graph: START → model_step → route_after_model → {tool_step, END}. tool_step → model_step (unconditional edge back).
- Initialize state with the user's message, invoke the graph, and return the final state as the required dict.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3b.py` (all 7 tests in the locked file)
2. **Handbook question:** `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
3. **Claims question:** `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033)
4. **Refused question:** `uv run ask.py "Show me E012's claims" --as E017` (should refuse with no AI or tool call)
5. **Full desk check:** `uv run check.py` (all lines PASS)

## What I Will Not Do

- **Conversation memory:** Each call to `agent.answer()` is independent; no history is kept across messages.
- **Questions back to the user:** The agent does not ask clarifying questions; it answers from the tools or says it cannot answer.
- **YAML allow-list:** No configuration file for which tools are allowed; all MCP tools are available.
- **Streaming:** The agent returns the complete answer at once, not streamed.
- **Custom error messages per tool:** Tool errors are passed to the model unchanged; the model decides how to explain them.

These features are in the full production build that the facilitator demonstrates, but are not part of this learning module.
