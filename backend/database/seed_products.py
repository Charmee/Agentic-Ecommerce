"""
Seeds the PostgreSQL database with realistic Indian-market product data
and indexes each product into Qdrant for semantic search.

Run with:
    python -m backend.database.seed_products
"""

import asyncio
import hashlib
import json
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.database import AsyncSessionLocal, init_db
from backend.database.models import Category, Inventory, Product, User
from backend.tools.vector_search import VectorSearchService

# ── Catalogue data ────────────────────────────────────────────────────────────

CATEGORIES = [
    {"name": "Laptops", "slug": "laptops", "description": "Notebooks and laptops"},
    {"name": "Smartphones", "slug": "smartphones", "description": "Mobile phones"},
    {"name": "Audio", "slug": "audio", "description": "Headphones, earphones, speakers"},
    {"name": "Keyboards", "slug": "keyboards", "description": "Mechanical & membrane keyboards"},
    {"name": "Monitors", "slug": "monitors", "description": "Computer displays"},
    {"name": "Mice", "slug": "mice", "description": "Computer mice and trackpads"},
    {"name": "Tablets", "slug": "tablets", "description": "Tablet computers"},
    {"name": "Cameras", "slug": "cameras", "description": "Digital cameras"},
]

PRODUCTS = [
    # ── Laptops ───────────────────────────────────────────────────────────────
    {
        "name": "ASUS ROG Strix G15 Gaming Laptop",
        "slug": "asus-rog-strix-g15-gaming",
        "description": (
            "Powerful gaming laptop featuring AMD Ryzen 9 processor and NVIDIA RTX 4060 GPU. "
            "Perfect for AAA gaming and content creation with a 144Hz IPS display. "
            "Excellent battery life for a gaming laptop at 8+ hours. "
            "RGB keyboard, fast NVMe SSD, 16GB DDR5 RAM."
        ),
        "features": {
            "GPU": "NVIDIA RTX 4060 8GB",
            "CPU": "AMD Ryzen 9 7945HX",
            "RAM": "16GB DDR5",
            "Storage": "512GB NVMe SSD",
            "Display": "15.6\" 144Hz IPS FHD",
            "Battery": "90Wh, ~8hrs",
            "Weight": "2.3 kg",
        },
        "specifications": {
            "OS": "Windows 11 Home",
            "Ports": "USB-A x3, USB-C, HDMI 2.1, RJ45",
            "WiFi": "WiFi 6E",
            "Bluetooth": "5.3",
        },
        "price": Decimal("89999"),
        "original_price": Decimal("99999"),
        "discount_percent": 10,
        "brand": "ASUS",
        "category_slug": "laptops",
        "tags": ["gaming", "rtx", "amd", "high-performance"],
        "rating": Decimal("4.5"),
        "review_count": 1243,
        "image_url": "https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=500",
    },
    {
        "name": "Lenovo IdeaPad Gaming 3 RTX 3050",
        "slug": "lenovo-ideapad-gaming-3-rtx3050",
        "description": (
            "Budget-friendly gaming laptop with NVIDIA RTX 3050 and Intel Core i5. "
            "Great entry-level gaming machine for esports titles and casual gaming. "
            "144Hz display, 8GB RAM upgradeable to 32GB, 512GB SSD. "
            "Ideal for students who game."
        ),
        "features": {
            "GPU": "NVIDIA RTX 3050 4GB",
            "CPU": "Intel Core i5-12500H",
            "RAM": "8GB DDR5 (upgradeable)",
            "Storage": "512GB NVMe SSD",
            "Display": "15.6\" 144Hz IPS FHD",
            "Battery": "45Wh, ~5hrs",
            "Weight": "2.2 kg",
        },
        "specifications": {
            "OS": "Windows 11 Home",
            "Ports": "USB-A x2, USB-C, HDMI, SD Card",
            "WiFi": "WiFi 6",
            "Bluetooth": "5.1",
        },
        "price": Decimal("54999"),
        "original_price": Decimal("64999"),
        "discount_percent": 15,
        "brand": "Lenovo",
        "category_slug": "laptops",
        "tags": ["gaming", "rtx", "budget", "student"],
        "rating": Decimal("4.2"),
        "review_count": 3421,
        "image_url": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=500",
    },
    {
        "name": "HP Pavilion 15 Laptop",
        "slug": "hp-pavilion-15-everyday",
        "description": (
            "Thin and lightweight everyday laptop for professionals and students. "
            "Intel Core i7, 16GB RAM, 1TB SSD. Excellent battery life of 10+ hours. "
            "No dedicated GPU but handles office work, video calls, light photo editing. "
            "Sleek design with backlit keyboard."
        ),
        "features": {
            "GPU": "Intel Iris Xe (integrated)",
            "CPU": "Intel Core i7-1255U",
            "RAM": "16GB DDR4",
            "Storage": "1TB NVMe SSD",
            "Display": "15.6\" FHD IPS",
            "Battery": "41Wh, ~10hrs",
            "Weight": "1.75 kg",
        },
        "specifications": {
            "OS": "Windows 11 Home",
            "Ports": "USB-A x2, USB-C, HDMI, SD Card",
            "WiFi": "WiFi 5",
            "Bluetooth": "4.2",
        },
        "price": Decimal("54999"),
        "original_price": Decimal("59999"),
        "discount_percent": 8,
        "brand": "HP",
        "category_slug": "laptops",
        "tags": ["ultrabook", "office", "battery-life", "lightweight"],
        "rating": Decimal("4.3"),
        "review_count": 2187,
        "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500",
    },
    {
        "name": "MSI Titan GT77 RTX 4090",
        "slug": "msi-titan-gt77-rtx4090",
        "description": (
            "Ultimate gaming laptop with NVIDIA RTX 4090 and Intel Core i9. "
            "Absolute beast for 4K gaming, 3D rendering, and ML workloads. "
            "Cherry MX mechanical keyboard, 360Hz display, Thunderbolt 4. "
            "For professionals who need desktop-class power in a laptop."
        ),
        "features": {
            "GPU": "NVIDIA RTX 4090 16GB",
            "CPU": "Intel Core i9-13980HX",
            "RAM": "64GB DDR5",
            "Storage": "2TB NVMe SSD RAID",
            "Display": "17.3\" 360Hz IPS UHD",
            "Battery": "99.9Wh",
            "Weight": "3.3 kg",
        },
        "specifications": {
            "OS": "Windows 11 Pro",
            "Ports": "Thunderbolt 4 x2, USB-A x3, HDMI 2.1, SD Card",
            "WiFi": "WiFi 6E",
            "Bluetooth": "5.3",
        },
        "price": Decimal("299999"),
        "original_price": Decimal("329999"),
        "discount_percent": 9,
        "brand": "MSI",
        "category_slug": "laptops",
        "tags": ["gaming", "rtx", "flagship", "workstation", "4k"],
        "rating": Decimal("4.7"),
        "review_count": 456,
        "image_url": "https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2?w=500",
    },
    {
        "name": "Apple MacBook Air M3",
        "slug": "apple-macbook-air-m3",
        "description": (
            "Ultra-thin laptop powered by Apple M3 chip. "
            "Exceptional battery life of 15+ hours, fanless design, stunning Retina display. "
            "Perfect for creative professionals, developers, and students. "
            "Best-in-class trackpad and keyboard."
        ),
        "features": {
            "GPU": "Apple M3 10-core GPU",
            "CPU": "Apple M3 8-core",
            "RAM": "16GB unified",
            "Storage": "512GB SSD",
            "Display": "13.6\" Liquid Retina",
            "Battery": "52.6Wh, ~15hrs",
            "Weight": "1.24 kg",
        },
        "specifications": {
            "OS": "macOS Sonoma",
            "Ports": "USB-C x2, MagSafe, 3.5mm",
            "WiFi": "WiFi 6E",
            "Bluetooth": "5.3",
        },
        "price": Decimal("114900"),
        "original_price": Decimal("119900"),
        "discount_percent": 4,
        "brand": "Apple",
        "category_slug": "laptops",
        "tags": ["macbook", "apple", "ultrabook", "creative", "battery-life"],
        "rating": Decimal("4.8"),
        "review_count": 5672,
        "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500",
    },
    # ── Keyboards ─────────────────────────────────────────────────────────────
    {
        "name": "Keychron K2 Pro Wireless Mechanical Keyboard",
        "slug": "keychron-k2-pro-wireless",
        "description": (
            "Compact 75% wireless mechanical keyboard with hot-swap switches. "
            "Compatible with Mac and Windows, RGB backlit, Bluetooth 5.1. "
            "Keychron Brown switches – tactile bump without clicky noise. "
            "Aluminium frame, PBT keycaps, great for typing and coding."
        ),
        "features": {
            "Layout": "75% (84 keys)",
            "Switches": "Keychron Brown (hot-swap)",
            "Connectivity": "Bluetooth 5.1 / USB-C",
            "Battery": "4000mAh",
            "RGB": "South-facing per-key RGB",
            "Frame": "Aluminium",
        },
        "price": Decimal("8499"),
        "original_price": Decimal("9999"),
        "discount_percent": 15,
        "brand": "Keychron",
        "category_slug": "keyboards",
        "tags": ["mechanical", "wireless", "bluetooth", "rgb", "compact"],
        "rating": Decimal("4.6"),
        "review_count": 2341,
        "image_url": "https://images.unsplash.com/photo-1541140532154-b024d705b90a?w=500",
    },
    {
        "name": "Corsair K70 RGB MK.2 Mechanical Keyboard",
        "slug": "corsair-k70-rgb-mk2",
        "description": (
            "Full-size premium gaming mechanical keyboard with Cherry MX Red switches. "
            "Aircraft-grade anodized brushed aluminum frame. "
            "Per-key dynamic RGB lighting, dedicated media controls, USB pass-through. "
            "Detachable wrist rest included."
        ),
        "features": {
            "Layout": "100% Full-size",
            "Switches": "Cherry MX Red (linear)",
            "Connectivity": "USB",
            "RGB": "Per-key dynamic RGB",
            "Frame": "Aluminium",
            "Extra": "Dedicated media controls, USB 2.0 pass-through",
        },
        "price": Decimal("11999"),
        "original_price": Decimal("14999"),
        "discount_percent": 20,
        "brand": "Corsair",
        "category_slug": "keyboards",
        "tags": ["mechanical", "gaming", "cherry-mx", "rgb", "full-size"],
        "rating": Decimal("4.4"),
        "review_count": 1876,
        "image_url": "https://images.unsplash.com/photo-1547394765-185e1e68f34e?w=500",
    },
    {
        "name": "Royal Kludge RK84 Wireless Mechanical",
        "slug": "royal-kludge-rk84-wireless",
        "description": (
            "Budget wireless mechanical keyboard under 5000. "
            "75% layout, hot-swap switches, Bluetooth 5.0 + USB dongle + wired. "
            "RGB backlighting, software for macros. "
            "Great value for money entry-level mechanical keyboard."
        ),
        "features": {
            "Layout": "75% (84 keys)",
            "Switches": "RK Brown (hot-swap)",
            "Connectivity": "BT 5.0 / 2.4GHz / USB-C",
            "Battery": "3800mAh",
            "RGB": "Per-key RGB",
        },
        "price": Decimal("3999"),
        "original_price": Decimal("5499"),
        "discount_percent": 27,
        "brand": "Royal Kludge",
        "category_slug": "keyboards",
        "tags": ["mechanical", "wireless", "budget", "rgb", "compact"],
        "rating": Decimal("4.1"),
        "review_count": 4523,
        "image_url": "https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=500",
    },
    # ── Smartphones ───────────────────────────────────────────────────────────
    {
        "name": "Samsung Galaxy S24 Ultra",
        "slug": "samsung-galaxy-s24-ultra",
        "description": (
            "Samsung's flagship smartphone with S Pen, 200MP camera, and AI features. "
            "Titanium frame, 6.8\" QHD+ AMOLED, Snapdragon 8 Gen 3. "
            "Galaxy AI features for photo editing, live translation, chat assist. "
            "Best Android phone for power users in 2024."
        ),
        "features": {
            "Processor": "Snapdragon 8 Gen 3",
            "RAM": "12GB",
            "Storage": "256GB",
            "Display": "6.8\" QHD+ AMOLED 120Hz",
            "Camera": "200MP + 12MP + 10MP + 50MP",
            "Battery": "5000mAh",
            "S Pen": "Yes",
        },
        "price": Decimal("129999"),
        "original_price": Decimal("134999"),
        "discount_percent": 4,
        "brand": "Samsung",
        "category_slug": "smartphones",
        "tags": ["android", "flagship", "camera", "s-pen", "5g"],
        "rating": Decimal("4.7"),
        "review_count": 8921,
        "image_url": "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=500",
    },
    {
        "name": "OnePlus 12 5G",
        "slug": "oneplus-12-5g",
        "description": (
            "Flagship killer from OnePlus with Hasselblad cameras and 100W fast charging. "
            "Snapdragon 8 Gen 3, 6.82\" LTPO AMOLED, 5400mAh battery. "
            "OxygenOS 14 based on Android 14. "
            "Best performance per rupee in premium segment."
        ),
        "features": {
            "Processor": "Snapdragon 8 Gen 3",
            "RAM": "12GB LPDDR5X",
            "Storage": "256GB UFS 3.1",
            "Display": "6.82\" LTPO AMOLED 120Hz",
            "Camera": "50MP Hasselblad + 48MP + 64MP",
            "Battery": "5400mAh, 100W wired",
            "Charging": "100W SUPERVOOC",
        },
        "price": Decimal("64999"),
        "original_price": Decimal("69999"),
        "discount_percent": 7,
        "brand": "OnePlus",
        "category_slug": "smartphones",
        "tags": ["android", "flagship", "fast-charging", "hasselblad", "5g"],
        "rating": Decimal("4.5"),
        "review_count": 6234,
        "image_url": "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=500",
    },
    # ── Audio ──────────────────────────────────────────────────────────────────
    {
        "name": "Sony WH-1000XM5 Wireless Headphones",
        "slug": "sony-wh1000xm5",
        "description": (
            "Industry-leading noise cancelling headphones with 30-hour battery life. "
            "Premium sound quality, multipoint Bluetooth, speak-to-chat feature. "
            "Foldable design, touch controls, crystal-clear call quality. "
            "Best noise cancelling headphones for travel and work."
        ),
        "features": {
            "Type": "Over-ear",
            "ANC": "Industry-leading ANC",
            "Battery": "30 hours (ANC on)",
            "Connectivity": "Bluetooth 5.2, 3.5mm",
            "Codec": "LDAC, AAC, SBC",
            "Multipoint": "2 devices simultaneously",
        },
        "price": Decimal("24999"),
        "original_price": Decimal("29999"),
        "discount_percent": 17,
        "brand": "Sony",
        "category_slug": "audio",
        "tags": ["anc", "wireless", "over-ear", "premium", "travel"],
        "rating": Decimal("4.8"),
        "review_count": 12456,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500",
    },
    {
        "name": "boAt Rockerz 550 Wireless Headphones",
        "slug": "boat-rockerz-550",
        "description": (
            "Budget wireless headphones with 20-hour battery and booming bass. "
            "40mm drivers, comfortable earpads, foldable design. "
            "Built-in mic for calls, compatible with Alexa. "
            "Best budget headphones under 2000 for everyday use."
        ),
        "features": {
            "Type": "Over-ear",
            "Driver": "40mm",
            "Battery": "20 hours",
            "Connectivity": "Bluetooth 5.0, 3.5mm AUX",
            "Mic": "Built-in",
        },
        "price": Decimal("1499"),
        "original_price": Decimal("2990"),
        "discount_percent": 50,
        "brand": "boAt",
        "category_slug": "audio",
        "tags": ["budget", "wireless", "bass", "over-ear"],
        "rating": Decimal("4.0"),
        "review_count": 45231,
        "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?w=500",
    },
    # ── Monitors ──────────────────────────────────────────────────────────────
    {
        "name": "LG UltraGear 27GP850-B 165Hz Gaming Monitor",
        "slug": "lg-ultragear-27gp850-165hz",
        "description": (
            "27\" Nano IPS gaming monitor with 165Hz refresh rate and 1ms response. "
            "QHD resolution (2560x1440), G-Sync compatible, HDR400. "
            "USB-C, HDMI 2.0, DisplayPort 1.4. "
            "Excellent color accuracy for both gaming and content creation."
        ),
        "features": {
            "Size": "27 inch",
            "Resolution": "2560×1440 QHD",
            "Panel": "Nano IPS",
            "Refresh Rate": "165Hz",
            "Response Time": "1ms GTG",
            "HDR": "HDR400",
            "Sync": "G-Sync Compatible, FreeSync Premium Pro",
        },
        "price": Decimal("29999"),
        "original_price": Decimal("34999"),
        "discount_percent": 14,
        "brand": "LG",
        "category_slug": "monitors",
        "tags": ["gaming", "qhd", "ips", "165hz", "g-sync"],
        "rating": Decimal("4.6"),
        "review_count": 3241,
        "image_url": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=500",
    },
]

DEMO_USERS = [
    {
        "email": "demo@example.com",
        "username": "demo_user",
        "full_name": "Demo User",
        "hashed_password": hashlib.sha256(b"demo1234").hexdigest(),
        "preferences": {"categories": ["laptops", "keyboards"], "budget_range": "50000-100000"},
    },
    {
        "email": "admin@example.com",
        "username": "admin",
        "full_name": "Platform Admin",
        "hashed_password": hashlib.sha256(b"admin1234").hexdigest(),
        "role": "admin",
    },
]


async def seed_database(session: AsyncSession) -> dict[str, list]:
    """Insert categories, products, inventory, and users. Returns created objects."""
    print("🌱  Seeding database...")

    # ── Categories ────────────────────────────────────────────────────────────
    cat_map: dict[str, Category] = {}
    for c in CATEGORIES:
        cat = Category(**c)
        session.add(cat)
        cat_map[c["slug"]] = cat

    await session.flush()
    print(f"  ✅ {len(CATEGORIES)} categories created")

    # ── Users ─────────────────────────────────────────────────────────────────
    for u_data in DEMO_USERS:
        user = User(**u_data)
        session.add(user)

    await session.flush()
    print(f"  ✅ {len(DEMO_USERS)} users created")

    # ── Products + Inventory ──────────────────────────────────────────────────
    created_products: list[Product] = []
    for idx, p_data in enumerate(PRODUCTS):
        cat_slug = p_data.pop("category_slug")
        p_data["category_id"] = cat_map[cat_slug].id
        p_data["vector_id"] = f"product_{idx + 1}"

        product = Product(**p_data)
        session.add(product)
        await session.flush()

        inv = Inventory(
            product_id=product.id,
            quantity=100,
            reserved_quantity=0,
            reorder_point=10,
            reorder_quantity=50,
            warehouse_location=f"WH-A-{idx + 1:03d}",
        )
        session.add(inv)
        created_products.append(product)

    await session.flush()
    print(f"  ✅ {len(PRODUCTS)} products with inventory created")
    return {"products": created_products}


async def index_products_in_qdrant(products: list[Product]) -> None:
    """Create Qdrant collection and index all products."""
    print("🔍  Indexing products in Qdrant...")
    vector_service = VectorSearchService()
    await vector_service.initialize()

    docs = []
    for p in products:
        # Combine all searchable text into one embedding document
        text = (
            f"{p.name}. {p.description or ''} "
            f"Brand: {p.brand}. "
            f"Features: {json.dumps(p.features or {})}. "
            f"Tags: {', '.join(p.tags or [])}."
        )
        docs.append({
            "id": p.vector_id or f"product_{p.id}",
            "text": text,
            "payload": {
                "product_id": p.id,
                "name": p.name,
                "price": float(p.price),
                "brand": p.brand,
                "rating": float(p.rating),
                "discount_percent": p.discount_percent,
                "tags": p.tags or [],
            },
        })

    await vector_service.upsert_documents(docs)
    print(f"  ✅ {len(docs)} products indexed in Qdrant")


async def main() -> None:
    await init_db()
    async with AsyncSessionLocal() as session:
        result = await seed_database(session)
        await session.commit()
        # Index into Qdrant after DB commit so IDs are stable
        await index_products_in_qdrant(result["products"])

    print("\n🎉  Seeding complete! Platform is ready.")


if __name__ == "__main__":
    asyncio.run(main())
