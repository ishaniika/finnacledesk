"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_calls: list
    tool_results: list[dict]
    reply: str
    # Additional context passed through state
    session: ClientSession
    asker_id: str
    tools: list[dict]


async def model_node(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and available tools."""
    conversation = state["conversation"]
    tools = state["tools"]
    
    # Call the model (async)
    result = await call_model(conversation, tools)
    
    # Append the model's response to conversation
    conversation.append(result["content"])
    
    # Update state
    state["conversation"] = conversation
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add AI step to steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool calls and reply text
    state["tool_calls"] = result["tool_calls"]
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_node(state: AgentState) -> AgentState:
    """Execute the requested tools and return results to the model."""
    tool_calls = state["tool_calls"]
    session = state["session"]
    asker_id = state["asker_id"]
    
    calls_and_results = []
    
    # Execute each tool call
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, dict(call.args), asker_id)
            seconds = round(time.time() - start, 2)
            
            # Add tool step
            state["steps"].append(tool_step(call.name, result, seconds))
            
            # Store tool result
            state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        except Exception as e:
            seconds = round(time.time() - start, 2)
            
            # Add failed tool step
            state["steps"].append(tool_step(call.name, e, seconds))
            
            calls_and_results.append((call, e))
    
    # Append tool results as a message to the conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear tool_calls for next iteration
    state["tool_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide whether to call tools or end after a model call."""
    # Go to tools if the model requested them AND we haven't hit the limit
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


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
    # Get available tools from MCP server
    tools = await list_tools(session)
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_calls": [],
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Run the graph (async)
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

