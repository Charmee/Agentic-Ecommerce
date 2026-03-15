"""
Recommendation tools based on purchase history and co-purchase patterns.

Two strategies:
  1. purchase_history_recommendations – "You bought X; try Y from the same category/brand"
  2. frequently_bought_together       – "Customers who bought X also bought Y"
"""

from __future__ import annotations

import json
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from backend.database.database import AsyncSessionLocal
from backend.database.models import (
    Inventory,
    Order,
    OrderItem,
    Product,
    User,
)


@tool
async def get_purchase_history_recommendations(
    user_id: int,
    limit: int = 5,
) -> str:
    """
    Recommend products based on the user's past purchases.

    Looks at categories and brands the user has bought before and
    surfaces top-rated products they haven't purchased yet.

    Args:
        user_id: ID of the current user
        limit:   Max number of recommendations to return
    """
    async with AsyncSessionLocal() as db:
        # Fetch all products the user has ordered
        bought_stmt = (
            select(OrderItem.product_id)
            .join(Order, Order.id == OrderItem.order_id)
            .where(Order.user_id == user_id)
        )
        bought_result = await db.execute(bought_stmt)
        bought_ids = {row[0] for row in bought_result.fetchall()}

        if not bought_ids:
            # Cold start – return top-rated products overall
            stmt = (
                select(Product)
                .options(selectinload(Product.inventory))
                .where(Product.is_active == True)
                .order_by(Product.rating.desc(), Product.review_count.desc())
                .limit(limit)
            )
            result = await db.execute(stmt)
            products = result.scalars().all()
            source = "top_rated"
        else:
            # Find categories/brands of previously bought products
            profile_stmt = select(Product.category_id, Product.brand).where(
                Product.id.in_(bought_ids)
            )
            profile_result = await db.execute(profile_stmt)
            rows = profile_result.fetchall()
            cat_ids = {r[0] for r in rows if r[0]}
            brands = {r[1] for r in rows if r[1]}

            stmt = (
                select(Product)
                .options(selectinload(Product.inventory))
                .where(
                    Product.is_active == True,
                    Product.id.notin_(bought_ids),
                    (
                        Product.category_id.in_(cat_ids)
                        | Product.brand.in_(brands)
                    ),
                )
                .order_by(Product.rating.desc(), Product.discount_percent.desc())
                .limit(limit)
            )
            result = await db.execute(stmt)
            products = result.scalars().all()
            source = "purchase_history"

    return json.dumps(
        {
            "recommendations": [
                {
                    "product_id": p.id,
                    "name": p.name,
                    "brand": p.brand,
                    "price": float(p.price),
                    "original_price": float(p.original_price) if p.original_price else None,
                    "discount_percent": p.discount_percent,
                    "rating": float(p.rating),
                    "in_stock": (p.inventory.available_quantity > 0) if p.inventory else False,
                    "image_url": p.image_url,
                }
                for p in products
            ],
            "source": source,
            "count": len(products),
        },
        ensure_ascii=False,
    )


@tool
async def get_frequently_bought_together(
    product_id: int,
    limit: int = 4,
) -> str:
    """
    Find products frequently purchased in the same order as the given product.

    Uses co-purchase data from order history ("customers also bought").

    Args:
        product_id: Seed product ID
        limit:      Max number of companion products to return
    """
    async with AsyncSessionLocal() as db:
        # Step 1: find all orders that contain this product
        order_ids_stmt = select(OrderItem.order_id).where(
            OrderItem.product_id == product_id
        )
        order_ids_result = await db.execute(order_ids_stmt)
        order_ids = [r[0] for r in order_ids_result.fetchall()]

        if not order_ids:
            return json.dumps(
                {"message": "Not enough purchase data for this product.", "products": []}
            )

        # Step 2: count co-purchased products
        co_stmt = (
            select(
                OrderItem.product_id,
                func.count(OrderItem.product_id).label("freq"),
            )
            .where(
                OrderItem.order_id.in_(order_ids),
                OrderItem.product_id != product_id,
            )
            .group_by(OrderItem.product_id)
            .order_by(func.count(OrderItem.product_id).desc())
            .limit(limit)
        )
        co_result = await db.execute(co_stmt)
        co_rows = co_result.fetchall()

        if not co_rows:
            return json.dumps(
                {"message": "No co-purchase data available yet.", "products": []}
            )

        co_ids = [r[0] for r in co_rows]
        freq_map = {r[0]: r[1] for r in co_rows}

        # Step 3: fetch product details
        prod_stmt = (
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.id.in_(co_ids), Product.is_active == True)
        )
        prod_result = await db.execute(prod_stmt)
        products = prod_result.scalars().all()
        products.sort(key=lambda p: freq_map.get(p.id, 0), reverse=True)

    return json.dumps(
        {
            "products": [
                {
                    "product_id": p.id,
                    "name": p.name,
                    "brand": p.brand,
                    "price": float(p.price),
                    "discount_percent": p.discount_percent,
                    "rating": float(p.rating),
                    "co_purchase_count": freq_map.get(p.id, 0),
                    "in_stock": (p.inventory.available_quantity > 0) if p.inventory else False,
                    "image_url": p.image_url,
                }
                for p in products
            ],
            "count": len(products),
        },
        ensure_ascii=False,
    )
