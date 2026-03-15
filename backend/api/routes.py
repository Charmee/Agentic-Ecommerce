"""
FastAPI routes for the Agentic E-commerce Platform.

Endpoints:
  POST /api/chat              – main AI chat endpoint (streaming)
  GET  /api/products          – list / search products
  GET  /api/products/{id}     – product detail
  GET  /api/cart              – view cart
  POST /api/cart/add          – add to cart
  DELETE /api/cart/{id}       – remove from cart
  POST /api/checkout          – create order
  GET  /api/orders            – list user orders
  GET  /api/orders/{id}       – order detail / tracking
  GET  /api/health            – health check
"""

from __future__ import annotations

import json
import logging
from typing import Any, AsyncGenerator, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

logger = logging.getLogger(__name__)

from backend.database.database import get_db
from backend.database.models import Cart, CartItem, Inventory, Order, Product, User
from backend.services.session_store import delete_session, get_session, save_session
from backend.tools.cart_tools import (
    add_to_cart,
    remove_from_cart,
    view_cart,
)
from backend.tools.order_tools import checkout, get_user_orders, track_order
from backend.tools.vector_search import get_vector_service
from backend.workflows.shopping_graph import run_shopping_workflow

router = APIRouter()


# ── Request / Response Schemas ────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"
    user_id: int = 1  # demo user

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Message cannot be empty.")
        if len(v) > 2000:
            raise ValueError("Message too long (max 2000 characters).")
        return v


class AddToCartRequest(BaseModel):
    product_id: int
    user_id: int = 1
    quantity: int = 1

    @field_validator("quantity")
    @classmethod
    def quantity_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Quantity must be at least 1.")
        return v


class CheckoutRequest(BaseModel):
    user_id: int = 1
    shipping_address: Optional[str] = None


def _parse_tool_result(result: str) -> Any:
    """Parse JSON returned by a tool, raising HTTP 502 on malformed output."""
    try:
        return json.loads(result)
    except (json.JSONDecodeError, TypeError) as exc:
        logger.error("Tool returned non-JSON response: %s", result[:200])
        raise HTTPException(status_code=502, detail="Service returned an unexpected response.") from exc


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "agentic-ecommerce"}


# ── Chat ───────────────────────────────────────────────────────────────────────

@router.post("/chat")
async def chat(req: ChatRequest):
    """
    Send a message to the multi-agent AI system.
    Returns a streaming JSON-lines response for real-time display.
    """
    history = await get_session(req.session_id)

    # Fetch user preferences for personalization
    user_context = {"user_id": req.user_id}

    result = await run_shopping_workflow(
        user_message=req.message,
        conversation_history=history,
        user_context=user_context,
    )

    # Persist updated history to session store (Redis or in-memory fallback)
    updated_history = (
        history
        + [HumanMessage(content=req.message)]
        + [AIMessage(content=result["response"])]
    )
    await save_session(req.session_id, updated_history)

    return {
        "response": result["response"],
        "intent": result["intent"],
        "tool_calls": result["tool_calls"],
        "session_id": req.session_id,
    }


@router.delete("/chat/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session."""
    await delete_session(session_id)
    return {"message": f"Session '{session_id}' cleared."}


# ── Recommendations ────────────────────────────────────────────────────────────

@router.get("/recommendations")
async def get_recommendations(user_id: int = Query(1), limit: int = Query(5, le=20)):
    """Get personalised product recommendations based on purchase history."""
    from backend.tools.recommendation_tool import get_purchase_history_recommendations
    result = await get_purchase_history_recommendations.ainvoke(
        {"user_id": user_id, "limit": limit}
    )
    return _parse_tool_result(result)


@router.get("/products/{product_id}/bought-together")
async def bought_together(product_id: int, limit: int = Query(4, le=10)):
    """Get products frequently bought together with the given product."""
    from backend.tools.recommendation_tool import get_frequently_bought_together
    result = await get_frequently_bought_together.ainvoke(
        {"product_id": product_id, "limit": limit}
    )
    return _parse_tool_result(result)


# ── Products ───────────────────────────────────────────────────────────────────

@router.get("/products")
async def list_products(
    q: Optional[str] = Query(None, description="Natural language search query"),
    category: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    limit: int = Query(12, le=50),
    db: AsyncSession = Depends(get_db),
):
    """List products with optional semantic search and filters."""
    if q:
        # Use vector search for semantic queries
        vector_svc = await get_vector_service()
        filters = {}
        if max_price:
            filters["max_price"] = max_price
        if min_price:
            filters["min_price"] = min_price
        if brand:
            filters["brand"] = brand

        hits = await vector_svc.search(q, limit=limit, filters=filters)
        product_ids = [h["product_id"] for h in hits if h["product_id"]]

        stmt = (
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.inventory))
            .where(Product.id.in_(product_ids), Product.is_active == True)
        )
        result = await db.execute(stmt)
        products = result.scalars().all()
        # Preserve vector ranking
        id_order = {pid: i for i, pid in enumerate(product_ids)}
        products = sorted(products, key=lambda p: id_order.get(p.id, 999))
    else:
        stmt = (
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.inventory))
            .where(Product.is_active == True)
            .limit(limit)
        )
        result = await db.execute(stmt)
        products = result.scalars().all()

    return {
        "products": [_serialize_product(p) for p in products],
        "count": len(products),
    }


@router.get("/products/{product_id}")
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """Get full product details."""
    stmt = (
        select(Product)
        .options(
            selectinload(Product.category),
            selectinload(Product.inventory),
            selectinload(Product.reviews),
        )
        .where(Product.id == product_id)
    )
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return _serialize_product(product, full=True)


# ── Cart ───────────────────────────────────────────────────────────────────────

@router.get("/cart")
async def get_cart(user_id: int = Query(1)):
    """View cart contents."""
    result = await view_cart.ainvoke({"user_id": user_id})
    return _parse_tool_result(result)


@router.post("/cart/add")
async def api_add_to_cart(req: AddToCartRequest):
    """Add product to cart."""
    result = await add_to_cart.ainvoke({
        "product_id": req.product_id,
        "user_id": req.user_id,
        "quantity": req.quantity,
    })
    return _parse_tool_result(result)


@router.delete("/cart/{product_id}")
async def api_remove_from_cart(product_id: int, user_id: int = Query(1)):
    """Remove product from cart."""
    result = await remove_from_cart.ainvoke({
        "product_id": product_id,
        "user_id": user_id,
    })
    return _parse_tool_result(result)


# ── Checkout ───────────────────────────────────────────────────────────────────

@router.post("/checkout")
async def api_checkout(req: CheckoutRequest):
    """Checkout: convert cart to order."""
    result = await checkout.ainvoke({
        "user_id": req.user_id,
        "shipping_address": req.shipping_address,
    })
    return _parse_tool_result(result)


# ── Orders ─────────────────────────────────────────────────────────────────────

@router.get("/orders")
async def list_orders(user_id: int = Query(1)):
    """List all orders for a user."""
    result = await get_user_orders.ainvoke({"user_id": user_id})
    return _parse_tool_result(result)


@router.get("/orders/{order_identifier}")
async def get_order(order_identifier: str, user_id: int = Query(1)):
    """Track a specific order."""
    result = await track_order.ainvoke({
        "order_identifier": order_identifier,
        "user_id": user_id,
    })
    return _parse_tool_result(result)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _serialize_product(p: Product, full: bool = False) -> dict[str, Any]:
    avail = p.inventory.available_quantity if p.inventory else 0
    out = {
        "id": p.id,
        "name": p.name,
        "slug": p.slug,
        "brand": p.brand,
        "price": float(p.price),
        "original_price": float(p.original_price) if p.original_price else None,
        "discount_percent": p.discount_percent,
        "rating": float(p.rating),
        "review_count": p.review_count,
        "in_stock": avail > 0,
        "image_url": p.image_url,
        "category": p.category.name if p.category else None,
        "tags": p.tags or [],
    }
    if full:
        out.update({
            "description": p.description,
            "features": p.features or {},
            "specifications": p.specifications or {},
            "images": p.images or [],
            "stock_qty": avail,
        })
    return out
