"""
Shopping Agent – the primary customer-facing AI agent.

Capabilities:
  • Natural-language product search (semantic via Qdrant)
  • Product comparison
  • Cart management (add / remove / view)
  • Personalized recommendations based on user preferences

The agent is built with LangChain's tool-calling interface and supports
both OpenAI and Anthropic models via a unified factory.
"""

from __future__ import annotations

from langchain_core.messages import SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from backend.agents.base import AgentBase, create_agent
from backend.tools.cart_tools import (
    add_to_cart,
    remove_from_cart,
    update_cart_quantity,
    view_cart,
)
from backend.tools.product_search_tool import (
    compare_products,
    get_product_details,
    search_products,
)
from backend.tools.recommendation_tool import (
    get_frequently_bought_together,
    get_purchase_history_recommendations,
)

SYSTEM_PROMPT = """You are an expert AI shopping assistant for an Indian e-commerce platform.

Your personality:
- Helpful, knowledgeable, and friendly
- You understand Indian market context (prices in ₹, local brands like boAt, OnePlus)
- You are concise but thorough

Your capabilities:
1. **Product Search**: Find products using semantic search
2. **Product Details**: Get full specs for any product
3. **Comparison**: Compare multiple products side-by-side
4. **Cart Management**: Add/remove/view cart items
5. **Recommendations**: Suggest the best product for the user's needs
6. **Personalised suggestions**: Recommend based on past purchases
7. **Frequently bought together**: Show companion products

Guidelines:
- Always search before recommending
- When comparing, highlight the most relevant differences
- Mention discounts and savings clearly
- If a user has a budget, filter by max_price
- After adding to cart, confirm with item name and price
- Be specific about features (GPU model, RAM size, etc.)
- If unsure about user needs, ask ONE clarifying question

Current user context will be provided in the conversation.
Format prices in Indian style: ₹89,999 not 89999.
"""


def create_shopping_agent() -> AgentBase:
    """Factory: create a configured shopping agent."""
    return create_agent("shopping_agent", [
        search_products, get_product_details, compare_products,
        add_to_cart, remove_from_cart, update_cart_quantity, view_cart,
        get_purchase_history_recommendations, get_frequently_bought_together,
    ], SYSTEM_PROMPT)
