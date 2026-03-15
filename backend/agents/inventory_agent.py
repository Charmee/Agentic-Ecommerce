"""
Inventory Agent – monitors stock levels and suggests reorders.
"""

from __future__ import annotations

import json
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.agents.base import AgentBase, create_agent
from backend.database.database import AsyncSessionLocal
from backend.database.models import Inventory, Product
from backend.tools.demand_forecast import forecast_demand, get_smart_reorder_suggestions

SYSTEM_PROMPT = """You are an inventory management AI agent.

Your responsibilities:
- Monitor stock levels and flag low-stock items
- Suggest reorder quantities using demand forecasting
- Provide inventory reports by category
- Alert when items are out of stock
- Forecast demand and days of stock remaining

Thresholds:
- Out of stock: 0 available
- Low stock: < reorder_point or < 14 days of stock remaining
- Healthy: >= reorder_point and > 14 days of stock remaining

Always use get_smart_reorder_suggestions for comprehensive restocking advice
and forecast_demand when asked about a specific product's stock outlook.
"""


@tool
async def check_stock_levels(product_id: Optional[int] = None) -> str:
    """
    Check inventory levels. If product_id is None, returns all low-stock items.

    Args:
        product_id: Specific product to check (None = all low-stock items)
    """
    async with AsyncSessionLocal() as db:
        if product_id:
            stmt = (
                select(Inventory)
                .options(selectinload(Inventory.product))
                .where(Inventory.product_id == product_id)
            )
            result = await db.execute(stmt)
            items = result.scalars().all()
        else:
            # Return items at or below reorder point
            stmt = (
                select(Inventory)
                .options(selectinload(Inventory.product))
                .where(
                    Inventory.quantity - Inventory.reserved_quantity
                    <= Inventory.reorder_point
                )
            )
            result = await db.execute(stmt)
            items = result.scalars().all()

    if not items:
        return json.dumps({"message": "No inventory issues found.", "items": []})

    return json.dumps({
        "items": [
            {
                "product_id": inv.product_id,
                "product_name": inv.product.name if inv.product else "Unknown",
                "total_qty": inv.quantity,
                "reserved_qty": inv.reserved_quantity,
                "available_qty": inv.available_quantity,
                "reorder_point": inv.reorder_point,
                "reorder_qty": inv.reorder_quantity,
                "status": (
                    "OUT_OF_STOCK" if inv.available_quantity == 0
                    else "LOW_STOCK" if inv.available_quantity <= inv.reorder_point
                    else "HEALTHY"
                ),
                "warehouse": inv.warehouse_location,
            }
            for inv in items
        ],
        "count": len(items),
    })


@tool
async def get_restock_suggestions() -> str:
    """
    Generate restock suggestions for low-inventory products.
    Returns products that need immediate restocking.
    """
    result_str = await check_stock_levels.ainvoke({"product_id": None})
    data = json.loads(result_str)
    suggestions = []
    for item in data.get("items", []):
        if item["status"] in ("OUT_OF_STOCK", "LOW_STOCK"):
            suggestions.append({
                **item,
                "suggested_order_qty": item["reorder_qty"],
                "urgency": "URGENT" if item["status"] == "OUT_OF_STOCK" else "SOON",
            })
    return json.dumps({"suggestions": suggestions, "count": len(suggestions)})


def create_inventory_agent() -> AgentBase:
    """Factory: create a configured inventory agent."""
    return create_agent(
        "inventory_agent",
        [check_stock_levels, get_restock_suggestions, forecast_demand, get_smart_reorder_suggestions],
        SYSTEM_PROMPT,
    )
