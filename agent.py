"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content objects
    steps: list  # list of step dicts (from ai_step and tool_step)
    ai_calls: int  # count of AI calls made
    input_tokens: int  # sum of input tokens
    output_tokens: int  # sum of output tokens
    total_tokens: int  # sum of total tokens
    tool_results: list  # list of {"name": str, "data": any}
    reply: str  # final answer text
    last_tool_calls: list  # tool calls from the last model response (for routing)


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model step as a nested function (closure over session and asker_id)
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model with the conversation and tools."""
        # Get available tools from MCP server
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Append step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If model returned text, set reply
        if result["text"]:
            state["reply"] = result["text"]
        
        # Store tool calls for routing
        state["last_tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step as a nested function
    async def tool_step_func(state: AgentState) -> AgentState:
        """Call the requested tools and add results to conversation."""
        tool_calls = state["last_tool_calls"]
        calls_and_results = []
        
        for call in tool_calls:
            start_time = time.time()
            
            # Try to call the tool
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                # Add to tool_results (only if successful)
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                result = e
            
            elapsed = time.time() - start_time
            
            # Append step
            state["steps"].append(tool_step(call.name, result, elapsed))
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Add tool results to conversation
        tool_message = tool_reply(calls_and_results)
        state["conversation"].append(tool_message)
        
        return state
    
    # Define the routing function
    def route_after_model(state: AgentState) -> str:
        """Route to tool_step if model asked for tools and under limit, else END."""
        # Check if we've hit the max AI calls limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if model returned tool calls
        if not state["last_tool_calls"]:
            return END
        
        # Model asked for tools and we're under limit
        return "tool_step"
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "last_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_func)
    
    # Add edges
    graph.add_edge("tool_step", "model_step")  # tool always goes back to model
    graph.add_conditional_edges("model_step", route_after_model)  # model routes based on state
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
