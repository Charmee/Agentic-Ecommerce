"""
Agent-callable cart management tools.

Agents can add/remove items, view the cart, and get a subtotal.
"""

from __future__ import annotations

import json
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database.database import AsyncSessionLocal
from backend.database.models import Cart, CartItem, Inventory, Product


async def _get_or_create_cart(db, user_id: int) -> Cart:
    """Return existing cart or create one for the user."""
    stmt = select(Cart).where(Cart.user_id == user_id).options(
        selectinload(Cart.items).selectinload(CartItem.product)
    )
    result = await db.execute(stmt)
    cart = result.scalar_one_or_none()

    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.flush()

    return cart


@tool
async def add_to_cart(product_id: int, user_id: int, quantity: int = 1) -> str:
    """
    Add a product to the user's shopping cart.

    Checks inventory before adding. If the item is already in the cart,
    increases the quantity.

    Args:
        product_id: ID of the product to add
        user_id:    ID of the current user
        quantity:   Number of units to add (default 1)
    """
    async with AsyncSessionLocal() as db:
        # Validate product and stock
        stmt = (
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.id == product_id, Product.is_active == True)
        )
        result = await db.execute(stmt)
        product = result.scalar_one_or_none()

        if not product:
            return json.dumps({"success": False, "message": f"Product ID {product_id} not found."})

        avail = product.inventory.available_quantity if product.inventory else 0
        if avail < quantity:
            return json.dumps({
                "success": False,
                "message": f"Only {avail} units of '{product.name}' available.",
            })

        cart = await _get_or_create_cart(db, user_id)

        # Check if product already in cart
        stmt2 = select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.product_id == product_id
        )
        result2 = await db.execute(stmt2)
        existing = result2.scalar_one_or_none()

        if existing:
            existing.quantity += quantity
            action = "updated"
        else:
            db.add(CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity))
            action = "added"

        await db.commit()

    return json.dumps({
        "success": True,
        "action": action,
        "product": product.name,
        "quantity_added": quantity,
        "unit_price": float(product.price),
        "message": f"✅ '{product.name}' {action} to your cart.",
    })


@tool
async def remove_from_cart(product_id: int, user_id: int) -> str:
    """
    Remove a product from the user's shopping cart entirely.

    Args:
        product_id: ID of the product to remove
        user_id:    ID of the current user
    """
    async with AsyncSessionLocal() as db:
        stmt = (
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(selectinload(Cart.items))
        )
        result = await db.execute(stmt)
        cart = result.scalar_one_or_none()

        if not cart:
            return json.dumps({"success": False, "message": "Cart not found."})

        stmt2 = select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.product_id == product_id
        )
        result2 = await db.execute(stmt2)
        item = result2.scalar_one_or_none()

        if not item:
            return json.dumps({"success": False, "message": "Item not in cart."})

        await db.delete(item)
        await db.commit()

    return json.dumps({"success": True, "message": "Item removed from cart."})


@tool
async def view_cart(user_id: int) -> str:
    """
    Return the current contents of the user's cart.

    Includes item names, quantities, individual prices, and total amount.

    Args:
        user_id: ID of the current user
    """
    async with AsyncSessionLocal() as db:
        stmt = (
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(
                selectinload(Cart.items).selectinload(CartItem.product)
            )
        )
        result = await db.execute(stmt)
        cart = result.scalar_one_or_none()

    if not cart or not cart.items:
        return json.dumps({
            "items": [],
            "subtotal": 0,
            "message": "Your cart is empty.",
        })

    items_out = []
    subtotal = 0.0
    for ci in cart.items:
        line_total = float(ci.product.price) * ci.quantity
        subtotal += line_total
        items_out.append({
            "cart_item_id": ci.id,
            "product_id": ci.product_id,
            "name": ci.product.name,
            "brand": ci.product.brand,
            "quantity": ci.quantity,
            "unit_price": float(ci.product.price),
            "line_total": line_total,
            "image_url": ci.product.image_url,
        })

    return json.dumps({
        "items": items_out,
        "item_count": len(items_out),
        "subtotal": subtotal,
        "subtotal_display": f"₹{subtotal:,.2f}",
    }, ensure_ascii=False)


@tool
async def update_cart_quantity(product_id: int, user_id: int, quantity: int) -> str:
    """
    Set the exact quantity of a product in the cart.
    Use quantity=0 to remove the item.

    Args:
        product_id: ID of the product
        user_id:    ID of the current user
        quantity:   New quantity (0 = remove)
    """
    if quantity == 0:
        return await remove_from_cart.ainvoke({"product_id": product_id, "user_id": user_id})

    async with AsyncSessionLocal() as db:
        # Check stock
        stmt = (
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.id == product_id)
        )
        result = await db.execute(stmt)
        product = result.scalar_one_or_none()

        if not product:
            return json.dumps({"success": False, "message": "Product not found."})

        avail = product.inventory.available_quantity if product.inventory else 0
        if avail < quantity:
            return json.dumps({
                "success": False,
                "message": f"Only {avail} units available.",
            })

        stmt2 = (
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(selectinload(Cart.items))
        )
        result2 = await db.execute(stmt2)
        cart = result2.scalar_one_or_none()

        if not cart:
            return json.dumps({"success": False, "message": "Cart not found."})

        stmt3 = select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.product_id == product_id
        )
        result3 = await db.execute(stmt3)
        item = result3.scalar_one_or_none()

        if item:
            item.quantity = quantity
        else:
            db.add(CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity))

        await db.commit()

    return json.dumps({"success": True, "message": f"Quantity updated to {quantity}."})
