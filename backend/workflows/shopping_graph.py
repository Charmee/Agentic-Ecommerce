"""
LangGraph Multi-Agent Shopping Workflow.

Graph:
  START
    ↓
  intent_detection         ← classifies user intent
    ↓
  ┌──────────────────────────────────┐
  │  shopping / search / comparison  │ → shopping_agent
  │  pricing / deals                 │ → pricing_agent
  │  support / tracking / returns    │ → support_agent
  │  inventory (internal)            │ → inventory_agent
  └──────────────────────────────────┘
    ↓
  response_synthesis       ← formats final answer
    ↓
  END

State is a TypedDict shared across all nodes.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from backend.agents.base import build_llm
from backend.agents.inventory_agent import create_inventory_agent
from backend.agents.pricing_agent import create_pricing_agent
from backend.agents.shopping_agent import create_shopping_agent
from backend.agents.support_agent import create_support_agent

# ── State Definition ──────────────────────────────────────────────────────────

class ShoppingState(TypedDict):
    # Conversation history (managed by LangGraph's add_messages reducer)
    messages: Annotated[list[BaseMessage], add_messages]
    # Routing decision from intent_detection
    intent: str
    # User context (user_id, preferences, etc.)
    user_context: dict[str, Any]
    # Accumulate tool calls across nodes for observability
    tool_calls: list[dict[str, Any]]
    # Final formatted response text
    final_response: str


# ── Intent Detection ──────────────────────────────────────────────────────────

_INTENT_CLASSIFIER_PROMPT = """You are an intent classifier for an e-commerce AI platform.

Given the user's latest message, classify the intent into exactly one of:
  - "shopping"   – product search, recommendations, comparisons, cart management, checkout
  - "pricing"    – price analysis, deals, discounts, EMI queries
  - "support"    – order tracking, returns, refunds, delivery questions, complaints
  - "inventory"  – stock level queries (admin only)
  - "general"    – greetings, platform info, anything else

Respond with ONLY the intent word, nothing else.
"""


async def intent_detection(state: ShoppingState) -> dict:
    """Classify user intent to route to the correct agent."""
    llm = build_llm(temperature=0)
    messages = state["messages"]

    # Take the last human message for classification
    last_human = next(
        (m for m in reversed(messages) if isinstance(m, HumanMessage)), None
    )
    if not last_human:
        return {"intent": "general"}

    classifier_messages = [
        SystemMessage(content=_INTENT_CLASSIFIER_PROMPT),
        HumanMessage(content=last_human.content),
    ]

    response = await llm.ainvoke(classifier_messages)
    intent = response.content.strip().lower()

    # Validate and normalize
    valid_intents = {"shopping", "pricing", "support", "inventory", "general"}
    if intent not in valid_intents:
        intent = "shopping"  # default

    return {"intent": intent}


# ── Agent Nodes ────────────────────────────────────────────────────────────────

async def shopping_node(state: ShoppingState) -> dict:
    """Run the shopping agent on the current conversation."""
    agent = create_shopping_agent()
    result = await agent.invoke(
        messages=state["messages"],
        user_context=state.get("user_context", {}),
    )
    return {
        "messages": [AIMessage(content=result["response"])],
        "tool_calls": state.get("tool_calls", []) + result.get("tool_calls", []),
        "final_response": result["response"],
    }


async def pricing_node(state: ShoppingState) -> dict:
    """Run the pricing agent."""
    agent = create_pricing_agent()
    result = await agent.invoke(
        messages=state["messages"],
        user_context=state.get("user_context", {}),
    )
    return {
        "messages": [AIMessage(content=result["response"])],
        "tool_calls": state.get("tool_calls", []) + result.get("tool_calls", []),
        "final_response": result["response"],
    }


async def support_node(state: ShoppingState) -> dict:
    """Run the customer support agent."""
    agent = create_support_agent()
    result = await agent.invoke(
        messages=state["messages"],
        user_context=state.get("user_context", {}),
    )
    return {
        "messages": [AIMessage(content=result["response"])],
        "tool_calls": state.get("tool_calls", []) + result.get("tool_calls", []),
        "final_response": result["response"],
    }


async def inventory_node(state: ShoppingState) -> dict:
    """Run the inventory agent."""
    agent = create_inventory_agent()
    result = await agent.invoke(
        messages=state["messages"],
        user_context=state.get("user_context", {}),
    )
    return {
        "messages": [AIMessage(content=result["response"])],
        "tool_calls": state.get("tool_calls", []) + result.get("tool_calls", []),
        "final_response": result["response"],
    }


async def general_node(state: ShoppingState) -> dict:
    """Handle greetings and general queries without specialized tools."""
    llm = build_llm()
    sys = SystemMessage(
        content=(
            "You are a friendly AI shopping assistant for an Indian e-commerce platform. "
            "Answer general questions helpfully. Encourage the user to search for products."
        )
    )
    response = await llm.ainvoke([sys] + state["messages"])
    return {
        "messages": [AIMessage(content=response.content)],
        "final_response": response.content,
    }


# ── Router ─────────────────────────────────────────────────────────────────────

def route_by_intent(
    state: ShoppingState,
) -> Literal["shopping", "pricing", "support", "inventory", "general"]:
    """LangGraph conditional edge: pick the next node from intent."""
    return state.get("intent", "shopping")


# ── Graph Assembly ─────────────────────────────────────────────────────────────

def build_shopping_graph():
    """Compile and return the LangGraph shopping workflow."""
    graph = StateGraph(ShoppingState)

    # Nodes
    graph.add_node("intent_detection", intent_detection)
    graph.add_node("shopping", shopping_node)
    graph.add_node("pricing", pricing_node)
    graph.add_node("support", support_node)
    graph.add_node("inventory", inventory_node)
    graph.add_node("general", general_node)

    # Edges
    graph.add_edge(START, "intent_detection")
    graph.add_conditional_edges(
        "intent_detection",
        route_by_intent,
        {
            "shopping": "shopping",
            "pricing": "pricing",
            "support": "support",
            "inventory": "inventory",
            "general": "general",
        },
    )

    # All agent nodes → END
    for node in ("shopping", "pricing", "support", "inventory", "general"):
        graph.add_edge(node, END)

    return graph.compile()


# Module-level compiled graph (singleton)
_graph = None


def get_shopping_graph():
    global _graph
    if _graph is None:
        _graph = build_shopping_graph()
    return _graph


async def run_shopping_workflow(
    user_message: str,
    conversation_history: list[BaseMessage],
    user_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Entry point: run the full multi-agent workflow for a user message.

    Args:
        user_message:         The user's text input
        conversation_history: Previous messages in the session
        user_context:         {user_id, preferences, ...}

    Returns:
        {
            "response":   str – agent's text response,
            "intent":     str – detected intent,
            "tool_calls": list – tools called during this turn,
        }
    """
    graph = get_shopping_graph()

    new_message = HumanMessage(content=user_message)
    initial_state: ShoppingState = {
        "messages": conversation_history + [new_message],
        "intent": "",
        "user_context": user_context or {},
        "tool_calls": [],
        "final_response": "",
    }

    final_state = await graph.ainvoke(initial_state)

    return {
        "response": final_state.get("final_response", ""),
        "intent": final_state.get("intent", ""),
        "tool_calls": final_state.get("tool_calls", []),
    }
