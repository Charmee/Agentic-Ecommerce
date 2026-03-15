"""
Agent-callable tools for order checkout and tracking.
"""

from __future__ import annotations

import json
import random
import string
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database.database import AsyncSessionLocal
from backend.tools.helpers import error_response
from backend.database.models import (
    Cart,
    CartItem,
    Inventory,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    User,
)


def _generate_order_number() -> str:
    """Generate a unique order number like ORD-2024-XKAB9."""
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    year = datetime.now().year
    return f"ORD-{year}-{suffix}"


@tool
async def checkout(user_id: int, shipping_address: Optional[str] = None) -> str:
    """
    Convert the user's cart into a confirmed order.

    Reserves inventory, creates order record, and clears the cart.
    Returns order number and summary.

    Args:
        user_id:          ID of the current user
        shipping_address: Delivery address (uses profile address if omitted)
    """
    async with AsyncSessionLocal() as db:
        # Set SERIALIZABLE isolation to prevent phantom/dirty reads during checkout
        await db.connection(execution_options={"isolation_level": "SERIALIZABLE"})

        # Fetch cart with items
        stmt = (
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(
                selectinload(Cart.items).selectinload(CartItem.product).selectinload(
                    Product.inventory
                )
            )
        )
        result = await db.execute(stmt)
        cart = result.scalar_one_or_none()

        if not cart or not cart.items:
            return error_response("Your cart is empty.")

        # Fetch user address if not provided
        if not shipping_address:
            user_stmt = select(User).where(User.id == user_id)
            user_result = await db.execute(user_stmt)
            user = user_result.scalar_one_or_none()
            shipping_address = user.address if user else "No address on file"

        # Validate stock and compute total
        total = Decimal("0")
        order_items_data = []

        for ci in cart.items:
            # Re-fetch inventory with row lock to prevent concurrent oversell
            inv_stmt = (
                select(Inventory)
                .where(Inventory.product_id == ci.product_id)
                .with_for_update()
            )
            inv_result = await db.execute(inv_stmt)
            inv = inv_result.scalar_one_or_none()

            avail = (inv.quantity - inv.reserved_quantity) if inv else 0
            if avail < ci.quantity:
                return error_response(
                    f"Insufficient stock for '{ci.product.name}'. "
                    f"Available: {avail}, Requested: {ci.quantity}"
                )

            line_total = ci.product.price * ci.quantity
            total += line_total
            order_items_data.append({
                "product_id": ci.product_id,
                "product_name": ci.product.name,
                "quantity": ci.quantity,
                "unit_price": ci.product.price,
                "total_price": line_total,
                "inventory": inv,
            })

        # Calculate shipping (free above ₹999)
        shipping = Decimal("0") if total >= 999 else Decimal("99")
        grand_total = total + shipping

        # Create order
        order = Order(
            order_number=_generate_order_number(),
            user_id=user_id,
            status=OrderStatus.CONFIRMED,
            total_amount=grand_total,
            shipping_amount=shipping,
            shipping_address=shipping_address,
            payment_method="COD",
            payment_status="pending",
            estimated_delivery=datetime.now(timezone.utc) + timedelta(days=5),
        )
        db.add(order)
        await db.flush()

        # Create order items and reserve inventory
        for item_data in order_items_data:
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=item_data["product_id"],
                    quantity=item_data["quantity"],
                    unit_price=item_data["unit_price"],
                    total_price=item_data["total_price"],
                )
            )
            # Reserve inventory
            inv = item_data["inventory"]
            if inv:
                inv.reserved_quantity += item_data["quantity"]

        # Clear cart
        for ci in cart.items:
            await db.delete(ci)

        await db.commit()

        order_summary = {
            "order_id": order.id,
            "order_number": order.order_number,
            "status": order.status.value,
            "items": [
                {
                    "name": d["product_name"],
                    "qty": d["quantity"],
                    "price": float(d["total_price"]),
                }
                for d in order_items_data
            ],
            "subtotal": float(total),
            "shipping": float(shipping),
            "total": float(grand_total),
            "shipping_address": shipping_address,
            "estimated_delivery": order.estimated_delivery.strftime("%B %d, %Y"),
            "message": f"🎉 Order {order.order_number} placed successfully!",
        }

    return json.dumps(order_summary, ensure_ascii=False)


@tool
async def track_order(order_identifier: str, user_id: int) -> str:
    """
    Track the status of an order by order number or order ID.

    Args:
        order_identifier: Order number (e.g. 'ORD-2024-XYZ123') or numeric order ID
        user_id:          ID of the current user (for ownership check)
    """
    async with AsyncSessionLocal() as db:
        stmt = select(Order).options(
            selectinload(Order.items).selectinload(OrderItem.product)
        )

        if order_identifier.isdigit():
            stmt = stmt.where(Order.id == int(order_identifier))
        else:
            stmt = stmt.where(Order.order_number == order_identifier.upper())

        result = await db.execute(stmt)
        order = result.scalar_one_or_none()

    if not order:
        return json.dumps({"found": False, "message": f"Order '{order_identifier}' not found."})

    if order.user_id != user_id:
        return json.dumps({"found": False, "message": "Order not found for this user."})

    # Build a timestamped tracking timeline derived from order dates
    placed_at = order.created_at
    confirmed_at = placed_at + timedelta(minutes=10)
    packed_at = placed_at + timedelta(hours=18)
    shipped_at = placed_at + timedelta(days=1)
    delivered_at = order.estimated_delivery or (placed_at + timedelta(days=5))

    def _fmt(dt: datetime) -> str:
        return dt.strftime("%b %d, %Y %H:%M")

    _status_index = {
        OrderStatus.PENDING: 0,
        OrderStatus.CONFIRMED: 1,
        OrderStatus.PROCESSING: 2,
        OrderStatus.SHIPPED: 3,
        OrderStatus.DELIVERED: 4,
        OrderStatus.CANCELLED: 1,
        OrderStatus.REFUNDED: 2,
    }
    current_idx = _status_index.get(order.status, 0)

    all_milestones = [
        {"step": "Order placed", "timestamp": _fmt(placed_at), "completed": current_idx >= 0},
        {"step": "Order confirmed", "timestamp": _fmt(confirmed_at), "completed": current_idx >= 1},
        {"step": "Being packed", "timestamp": _fmt(packed_at), "completed": current_idx >= 2},
        {"step": "Shipped", "timestamp": _fmt(shipped_at), "completed": current_idx >= 3},
        {"step": "Delivered", "timestamp": _fmt(delivered_at), "completed": current_idx >= 4},
    ]

    if order.status == OrderStatus.CANCELLED:
        all_milestones = [
            {"step": "Order placed", "timestamp": _fmt(placed_at), "completed": True},
            {"step": "Cancelled", "timestamp": _fmt(confirmed_at), "completed": True},
        ]
    elif order.status == OrderStatus.REFUNDED:
        all_milestones = [
            {"step": "Order placed", "timestamp": _fmt(placed_at), "completed": True},
            {"step": "Cancelled", "timestamp": _fmt(confirmed_at), "completed": True},
            {"step": "Refunded", "timestamp": _fmt(packed_at), "completed": True},
        ]

    return json.dumps({
        "found": True,
        "order_id": order.id,
        "order_number": order.order_number,
        "status": order.status.value,
        "timeline": all_milestones,
        "current_step": next(
            (m["step"] for m in reversed(all_milestones) if m["completed"]),
            "Order placed",
        ),
        "items": [
            {
                "name": oi.product.name,
                "quantity": oi.quantity,
                "price": float(oi.total_price),
            }
            for oi in order.items
        ],
        "total": float(order.total_amount),
        "shipping_address": order.shipping_address,
        "estimated_delivery": (
            order.estimated_delivery.strftime("%B %d, %Y")
            if order.estimated_delivery
            else "Not available"
        ),
        "placed_at": order.created_at.strftime("%B %d, %Y %H:%M"),
    }, ensure_ascii=False)


@tool
async def get_user_orders(user_id: int) -> str:
    """
    Return all orders for a user (most recent first).

    Args:
        user_id: ID of the current user
    """
    async with AsyncSessionLocal() as db:
        stmt = (
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items).selectinload(OrderItem.product))
            .order_by(Order.created_at.desc())
            .limit(10)
        )
        result = await db.execute(stmt)
        orders = result.scalars().all()

    if not orders:
        return json.dumps({"orders": [], "message": "You have no orders yet."})

    return json.dumps({
        "orders": [
            {
                "order_id": o.id,
                "order_number": o.order_number,
                "status": o.status.value,
                "total": float(o.total_amount),
                "item_count": len(o.items),
                "placed_at": o.created_at.strftime("%B %d, %Y"),
            }
            for o in orders
        ],
        "count": len(orders),
    }, ensure_ascii=False)
