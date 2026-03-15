"""
Pricing Agent – handles price analysis, discount suggestions, and deal alerts.
"""

from __future__ import annotations

import json
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import select

from backend.agents.base import AgentBase, create_agent
from backend.database.database import AsyncSessionLocal
from backend.database.models import Product

SYSTEM_PROMPT = """You are a pricing intelligence agent for an Indian e-commerce platform.

Your role:
- Analyze product pricing and value for money
- Identify the best deals and discounts
- Compare prices across similar products
- Suggest when to buy (e.g., "great deal – 20% off!")
- Calculate EMI options for expensive products

Always present prices in ₹ format.
Calculate EMI as: EMI = Price / 12 months (approximate, 0% for simplicity).
"""


@tool
async def get_price_analysis(product_id: int) -> str:
    """
    Analyse the pricing, discount, and value-for-money of a product.

    Args:
        product_id: Product to analyse
    """
    async with AsyncSessionLocal() as db:
        stmt = select(Product).where(Product.id == product_id)
        result = await db.execute(stmt)
        p = result.scalar_one_or_none()

    if not p:
        return json.dumps({"error": "Product not found."})

    savings = float(p.original_price - p.price) if p.original_price else 0
    emi_12 = float(p.price) / 12
    emi_6 = float(p.price) / 6

    verdict = "Average deal"
    if p.discount_percent >= 25:
        verdict = "🔥 Excellent deal – high discount!"
    elif p.discount_percent >= 15:
        verdict = "✅ Good deal"
    elif p.discount_percent >= 5:
        verdict = "🟡 Moderate discount"
    else:
        verdict = "💡 Low discount – watch for better deals"

    return json.dumps({
        "product_id": p.id,
        "name": p.name,
        "current_price": float(p.price),
        "original_price": float(p.original_price) if p.original_price else None,
        "discount_percent": p.discount_percent,
        "you_save": savings,
        "verdict": verdict,
        "emi_options": {
            "6_months": round(emi_6, 2),
            "12_months": round(emi_12, 2),
        },
        "value_score": round(float(p.rating) * (1 + p.discount_percent / 100), 2),
    }, ensure_ascii=False)


@tool
async def find_best_deals(
    category_slug: Optional[str] = None,
    min_discount: int = 10,
    limit: int = 5,
) -> str:
    """
    Find products with the highest discounts.

    Args:
        category_slug: Optional category to filter (e.g. 'laptops')
        min_discount:  Minimum discount percentage (default 10)
        limit:         Number of results
    """
    from sqlalchemy import desc
    from backend.database.models import Category

    async with AsyncSessionLocal() as db:
        stmt = (
            select(Product)
            .where(
                Product.is_active == True,
                Product.discount_percent >= min_discount,
            )
            .order_by(desc(Product.discount_percent))
            .limit(limit)
        )

        if category_slug:
            cat_stmt = select(Category.id).where(Category.slug == category_slug)
            cat_result = await db.execute(cat_stmt)
            cat_id = cat_result.scalar_one_or_none()
            if cat_id:
                stmt = stmt.where(Product.category_id == cat_id)

        result = await db.execute(stmt)
        products = result.scalars().all()

    return json.dumps({
        "deals": [
            {
                "product_id": p.id,
                "name": p.name,
                "price": float(p.price),
                "original_price": float(p.original_price) if p.original_price else None,
                "discount_percent": p.discount_percent,
                "savings": float(p.original_price - p.price) if p.original_price else 0,
                "rating": float(p.rating),
            }
            for p in products
        ],
        "count": len(products),
    }, ensure_ascii=False)


def create_pricing_agent() -> AgentBase:
    """Factory: create a configured pricing agent."""
    return create_agent("pricing_agent", [get_price_analysis, find_best_deals], SYSTEM_PROMPT)
