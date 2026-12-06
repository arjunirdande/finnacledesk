# Module 3b: Requirements

## Goal

Add a guard function and an AI agent to FinnacleDesk so employees can ask questions that the agent answers by calling tools (searching the handbook or reading expense claims). The guard enforces privacy by refusing questions about other employees before any AI work happens. The agent enforces cost control by stopping after 4 AI calls.

## Functional Requirements

### FR1: Guard Detects Staff IDs
The guard inspects the message text for staff ID patterns (letter E followed by 3 digits, case-insensitive: E012, e012). If the message contains a staff ID other than the asker's own, the guard returns a refusal with a title and reason. If the message contains no staff ID or only the asker's ID, the guard returns None and the message proceeds to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" asked by E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" asked by E017 both pass through.

### FR2: Agent Runs a Model-Tool Loop
The agent uses a LangGraph StateGraph with two nodes (model_step and tool_step) and one conditional edge. The model_step calls the AI model with the conversation and available tools; if the model requests tools and fewer than 4 AI calls have been made, the edge routes to tool_step. The tool_step calls the requested tools and adds their results to the conversation, then routes back to model_step. When the model returns text (an answer) or 4 AI calls have been made, the edge routes to END.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (request tool, then answer) and that the tool result includes the expected claim. `test_the_agent_stops_after_four_ai_calls` checks that a model that never stops asking for tools is cut off at 4 AI calls.

### FR3: Steps Appear in Order
The agent returns a list of steps (each step is a dict with "kind" and "title") in the order they happened: AI call 1, tool call, AI call 2, etc. Each AI step and tool step records how long it took and, for AI steps, how many tokens were used.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are `["ai", "tool", "ai"]` for a one-tool-call conversation.

### FR4: Usage Counts Are Summed
The agent returns ai_calls (how many times the model was called), and input_tokens, output_tokens, and total_tokens summed across all AI calls.

**Test:** `test_the_tokens_are_added_up` checks that two AI calls with 100 input / 20 output each sum to 200 input / 40 output / 240 total.

## Guardrails

### GR1: Privacy - No Cross-Employee Access (Code-Enforced)
A question about another employee's data is refused in `guard.refusal_for()` before any AI call or tool call happens. This ensures that even if the AI model is confused or manipulated by prompt injection, the question never reaches it. The guard uses a regex pattern `\b[Ee]\d{3}\b` to find staff IDs, compares each to the asker's ID (case-insensitive), and refuses if any mismatch is found.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that a refused message returns a refusal step and that the fake model's call count is 0.

### GR2: Cost Control - Maximum 4 AI Calls (Code-Enforced)
The agent's routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (where MAX_AI_CALLS is 4) and routes to END if true, even if the model is requesting more tools. This prevents a confused or looping model from making unbounded API calls. The check happens in code, not in the model's prompt, so the model cannot bypass it.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times in a row, and confirms the agent stops after 4 AI calls.

## How Each Requirement Will Be Tested

1. **Guard (FR1, GR1):** Unit tests with parametrized inputs (other employee IDs, no IDs, asker's own ID). Integration test through `handler.handle()` confirms no AI or tool call happens for a refused message.

2. **Agent loop (FR2, GR2):** Unit tests with a fake model that requests tools a controlled number of times. The fake model's call counter confirms how many AI calls happened.

3. **Steps and tokens (FR3, FR4):** Unit tests inspect the returned `steps` list and usage counts.

4. **End-to-end (all):** Two messages in a row through the chat page's POST /api/chat route (`test_two_messages_in_a_row_through_the_chat_page`) confirm the agent works in the real server environment with a fresh MCP connection per message.

5. **Manual smoke tests (success criteria):** `ask.py` commands for a handbook question (FR2), a claims question (FR2), and a refused question (FR1, GR1). `check.py` confirms the whole desk still works.
