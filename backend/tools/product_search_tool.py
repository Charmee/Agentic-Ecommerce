"""
Agent-callable tools for product search and comparison.

These functions are registered as LangChain tools and called by the Shopping Agent.
"""

from __future__ import annotations

import json
from typing import Any, Optional

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database.database import AsyncSessionLocal
from backend.database.models import Category, Inventory, Product
from backend.tools.vector_search import get_vector_service


@tool
async def search_products(
    query: str,
    max_price: Optional[float] = None,
    min_price: Optional[float] = None,
    brand: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 5,
) -> str:
    """
    Search for products using semantic similarity.

    Use this to find products matching the user's natural language description.
    Returns a JSON string with a list of matching products including name,
    price, rating, key features, and product_id.

    Args:
        query:     Natural language product description
        max_price: Maximum price in INR (e.g. 100000 for ₹1,00,000)
        min_price: Minimum price in INR
        brand:     Filter by brand name (e.g. "ASUS", "Sony")
        category:  Category slug (e.g. "laptops", "keyboards")
        limit:     Max number of results (default 5)
    """
    vector_svc = await get_vector_service()

    filters: dict[str, Any] = {}
    if max_price is not None:
        filters["max_price"] = max_price
    if min_price is not None:
        filters["min_price"] = min_price
    if brand:
        filters["brand"] = brand

    # Semantic search
    vector_results = await vector_svc.search(
        query=query,
        limit=limit * 2,  # over-fetch to allow DB filter
        filters=filters,
    )

    if not vector_results:
        return json.dumps({"products": [], "message": "No products found matching your search."})

    product_ids = [r["product_id"] for r in vector_results if r["product_id"]]

    # Enrich from PostgreSQL
    async with AsyncSessionLocal() as db:
        stmt = (
            select(Product)
            .options(
                selectinload(Product.category),
                selectinload(Product.inventory),
            )
            .where(Product.id.in_(product_ids), Product.is_active == True)
        )
        if category:
            stmt = stmt.join(Product.category).where(Category.slug == category)

        result = await db.execute(stmt)
        products = result.scalars().all()

    # Order to match vector relevance ranking
    id_order = {pid: i for i, pid in enumerate(product_ids)}
    products = sorted(products, key=lambda p: id_order.get(p.id, 999))[:limit]

    output = []
    for p in products:
        avail = p.inventory.available_quantity if p.inventory else 0
        output.append({
            "product_id": p.id,
            "name": p.name,
            "brand": p.brand,
            "price": float(p.price),
            "original_price": float(p.original_price) if p.original_price else None,
            "discount_percent": p.discount_percent,
            "rating": float(p.rating),
            "review_count": p.review_count,
            "in_stock": avail > 0,
            "stock_qty": avail,
            "features": p.features or {},
            "tags": p.tags or [],
            "category": p.category.name if p.category else None,
        })

    return json.dumps({"products": output, "count": len(output)}, ensure_ascii=False)


@tool
async def get_product_details(product_id: int) -> str:
    """
    Retrieve full details for a single product by its ID.

    Returns JSON with complete product info including specifications,
    features, inventory status, and pricing details.

    Args:
        product_id: The integer product ID
    """
    async with AsyncSessionLocal() as db:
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
        return json.dumps({"error": f"Product with ID {product_id} not found."})

    avail = product.inventory.available_quantity if product.inventory else 0

    # Aggregate recent reviews
    reviews_summary = []
    for r in (product.reviews or [])[:3]:
        reviews_summary.append({
            "rating": r.rating,
            "title": r.title,
            "body": r.body[:200] if r.body else None,
            "verified": r.verified_purchase,
        })

    return json.dumps({
        "product_id": product.id,
        "name": product.name,
        "brand": product.brand,
        "description": product.description,
        "price": float(product.price),
        "original_price": float(product.original_price) if product.original_price else None,
        "discount_percent": product.discount_percent,
        "savings": float(product.original_price - product.price) if product.original_price else 0,
        "rating": float(product.rating),
        "review_count": product.review_count,
        "in_stock": avail > 0,
        "stock_qty": avail,
        "features": product.features or {},
        "specifications": product.specifications or {},
        "tags": product.tags or [],
        "category": product.category.name if product.category else None,
        "recent_reviews": reviews_summary,
    }, ensure_ascii=False)


@tool
async def compare_products(product_ids: list[int]) -> str:
    """
    Compare multiple products side-by-side.

    Fetches details for each product and returns a structured comparison
    table with pros/cons for each. Use this when the user wants to choose
    between 2-4 products.

    Args:
        product_ids: List of integer product IDs to compare (max 4)
    """
    if len(product_ids) > 4:
        product_ids = product_ids[:4]

    async with AsyncSessionLocal() as db:
        stmt = (
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.id.in_(product_ids))
        )
        result = await db.execute(stmt)
        products = result.scalars().all()

    if not products:
        return json.dumps({"error": "No products found with those IDs."})

    comparison = []
    for p in products:
        avail = p.inventory.available_quantity if p.inventory else 0
        comparison.append({
            "product_id": p.id,
            "name": p.name,
            "brand": p.brand,
            "price": float(p.price),
            "discount_percent": p.discount_percent,
            "rating": float(p.rating),
            "review_count": p.review_count,
            "in_stock": avail > 0,
            "features": p.features or {},
            "tags": p.tags or [],
        })

    # Build a simple feature comparison matrix
    all_feature_keys: set[str] = set()
    for item in comparison:
        all_feature_keys.update(item["features"].keys())

    feature_matrix = {}
    for key in sorted(all_feature_keys):
        feature_matrix[key] = {
            item["name"]: item["features"].get(key, "—")
            for item in comparison
        }

    return json.dumps({
        "products": comparison,
        "feature_matrix": feature_matrix,
        "count": len(comparison),
    }, ensure_ascii=False)
