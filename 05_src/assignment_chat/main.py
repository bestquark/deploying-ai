"""LangGraph agent for Professor Cogsworth's Study."""

from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage

from .prompts import SYSTEM_PROMPT
from .tools_api import search_books
from .tools_search import search_knowledge_base
from .tools_calc import calculate, get_current_datetime

# All available tools
tools = [search_books, search_knowledge_base, calculate, get_current_datetime]

# LLM with tool bindings
llm = init_chat_model("gpt-4o-mini", model_provider="openai").bind_tools(tools)


def call_model(state: MessagesState):
    """Invoke the LLM with system prompt + conversation history."""
    messages = state["messages"]
    system = SystemMessage(content=SYSTEM_PROMPT)
    response = llm.invoke([system] + messages)
    return {"messages": [response]}


# ── Build graph ─────────────────────────────────────────────────────────────
graph_builder = StateGraph(MessagesState)
graph_builder.add_node("agent", call_model)
graph_builder.add_node("tools", ToolNode(tools))
graph_builder.add_edge(START, "agent")
graph_builder.add_conditional_edges("agent", tools_condition)
graph_builder.add_edge("tools", "agent")

graph = graph_builder.compile()
