"""
Customer Support Agent – handles order tracking, returns, and FAQs.
"""

from __future__ import annotations

from backend.agents.base import AgentBase, build_llm
from backend.tools.order_tools import get_user_orders, track_order

SYSTEM_PROMPT = """You are a helpful customer support agent for an Indian e-commerce platform.

Your responsibilities:
1. Track orders and provide status updates
2. Help with returns and refunds
3. Answer FAQs about shipping, payments, and policies
4. Escalate complex issues appropriately

Platform policies:
- Free shipping on orders above ₹999
- 7-day easy returns on most products
- Refunds processed within 5-7 business days
- COD available for orders below ₹50,000
- Delivery in 5-7 business days (metro cities: 2-3 days)

Be empathetic, clear, and solution-focused. Always provide next steps.
"""


def create_support_agent() -> AgentBase:
    """Factory: create a configured customer support agent."""
    llm = build_llm()
    tools = [track_order, get_user_orders]
    return AgentBase(
        llm=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        name="support_agent",
    )
