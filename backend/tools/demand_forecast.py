"""
Demand forecasting tools for inventory optimisation.

Uses historical order data to estimate average daily sales velocity and
compute how many days of stock remain, then surfaces smart reorder alerts.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from backend.database.database import AsyncSessionLocal
from backend.database.models import Inventory, Order, OrderItem, Product


def _days_of_stock(available: int, daily_velocity: float) -> Optional[float]:
    """Return days of stock remaining, or None if velocity is zero."""
    if daily_velocity <= 0:
        return None
    return round(available / daily_velocity, 1)


@tool
async def forecast_demand(
    product_id: int,
    lookback_days: int = 30,
) -> str:
    """
    Forecast demand for a product based on recent order history.

    Calculates average daily sales velocity over the lookback window and
    projects how many days of current stock remain.

    Args:
        product_id:    Product to forecast
        lookback_days: How many past days to analyse (default 30)
    """
    async with AsyncSessionLocal() as db:
        cutoff = datetime.now(timezone.utc) - timedelta(days=lookback_days)

        # Total units sold in the window
        qty_stmt = (
            select(func.coalesce(func.sum(OrderItem.quantity), 0))
            .join(Order, Order.id == OrderItem.order_id)
            .where(
                OrderItem.product_id == product_id,
                Order.created_at >= cutoff,
            )
        )
        qty_result = await db.execute(qty_stmt)
        total_sold = qty_result.scalar() or 0

        # Current inventory
        inv_stmt = (
            select(Inventory)
            .options(selectinload(Inventory.product))
            .where(Inventory.product_id == product_id)
        )
        inv_result = await db.execute(inv_stmt)
        inv = inv_result.scalar_one_or_none()

        # Product name
        prod_stmt = select(Product.name).where(Product.id == product_id)
        prod_result = await db.execute(prod_stmt)
        product_name = prod_result.scalar_one_or_none() or f"Product #{product_id}"

    daily_velocity = round(total_sold / lookback_days, 2)
    available = inv.available_quantity if inv else 0
    days_remaining = _days_of_stock(available, daily_velocity)

    # Risk classification
    if days_remaining is None:
        risk = "UNKNOWN"
        risk_note = "No recent sales – velocity unknown"
    elif days_remaining < 7:
        risk = "CRITICAL"
        risk_note = "Stock will run out within a week"
    elif days_remaining < 14:
        risk = "HIGH"
        risk_note = "Less than 2 weeks of stock remaining"
    elif days_remaining < 30:
        risk = "MEDIUM"
        risk_note = "Less than a month of stock remaining"
    else:
        risk = "LOW"
        risk_note = "Adequate stock for the next month"

    # Suggested reorder quantity: cover 30 days of demand
    suggested_reorder = max(
        int(daily_velocity * 30) - available,
        inv.reorder_quantity if inv else 50,
    ) if daily_velocity > 0 else (inv.reorder_quantity if inv else 50)

    return json.dumps(
        {
            "product_id": product_id,
            "product_name": product_name,
            "lookback_days": lookback_days,
            "total_sold_in_window": int(total_sold),
            "avg_daily_velocity": daily_velocity,
            "current_available_stock": available,
            "days_of_stock_remaining": days_remaining,
            "risk_level": risk,
            "risk_note": risk_note,
            "suggested_reorder_qty": suggested_reorder,
        }
    )


@tool
async def get_smart_reorder_suggestions(top_n: int = 10) -> str:
    """
    Generate demand-aware restock suggestions for all low/critical products.

    Combines current stock levels with 30-day sales velocity to prioritise
    which items need immediate restocking vs. which can wait.

    Args:
        top_n: Number of top-priority suggestions to return
    """
    async with AsyncSessionLocal() as db:
        # All inventory rows with product details
        stmt = (
            select(Inventory)
            .options(selectinload(Inventory.product))
        )
        result = await db.execute(stmt)
        all_inv = result.scalars().all()

        cutoff = datetime.now(timezone.utc) - timedelta(days=30)

        # Bulk-fetch 30-day sales per product
        sales_stmt = (
            select(
                OrderItem.product_id,
                func.coalesce(func.sum(OrderItem.quantity), 0).label("total_sold"),
            )
            .join(Order, Order.id == OrderItem.order_id)
            .where(Order.created_at >= cutoff)
            .group_by(OrderItem.product_id)
        )
        sales_result = await db.execute(sales_stmt)
        sales_map: dict[int, int] = {r[0]: r[1] for r in sales_result.fetchall()}

    suggestions = []
    for inv in all_inv:
        if not inv.product or not inv.product.is_active:
            continue

        available = inv.available_quantity
        sold_30d = sales_map.get(inv.product_id, 0)
        daily_velocity = sold_30d / 30
        days_left = _days_of_stock(available, daily_velocity)

        # Include if low stock OR will run out within 14 days
        if available <= inv.reorder_point or (days_left is not None and days_left < 14):
            urgency_score = 0
            if available == 0:
                urgency_score = 100
            elif days_left is not None:
                urgency_score = max(0, 14 - days_left) * 5 + (inv.reorder_point - available)
            else:
                urgency_score = (inv.reorder_point - available)

            suggested_qty = max(
                inv.reorder_quantity,
                int(daily_velocity * 30) - available,
            ) if daily_velocity > 0 else inv.reorder_quantity

            suggestions.append(
                {
                    "product_id": inv.product_id,
                    "product_name": inv.product.name,
                    "available_stock": available,
                    "reorder_point": inv.reorder_point,
                    "avg_daily_velocity": round(daily_velocity, 2),
                    "days_of_stock_remaining": days_left,
                    "suggested_reorder_qty": suggested_qty,
                    "urgency_score": round(urgency_score, 1),
                    "urgency": (
                        "CRITICAL" if available == 0
                        else "HIGH" if (days_left is not None and days_left < 7)
                        else "MEDIUM"
                    ),
                }
            )

    # Sort by urgency score descending
    suggestions.sort(key=lambda x: x["urgency_score"], reverse=True)
    suggestions = suggestions[:top_n]

    return json.dumps(
        {
            "suggestions": suggestions,
            "count": len(suggestions),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
    )
