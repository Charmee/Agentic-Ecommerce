# Agentic AI E-commerce Platform

A production-quality, portfolio-level AI e-commerce platform featuring **multi-agent systems**, **RAG/semantic search**, **LangGraph workflows**, **purchase-history recommendations**, **demand forecasting**, and a modern Next.js chat interface.

---

## What You Can Do

| As a **shopper** | As a **developer / portfolio reviewer** |
|------------------|----------------------------------------|
| Sign up or log in with a demo account | Explore a full-stack AI system end-to-end |
| Chat in plain English to find products | See LangGraph multi-agent orchestration in action |
| Filter by category (8 types), brand, and max price | Inspect typed FastAPI endpoints and SQLAlchemy async models |
| Get a personalised "Top picks for you" row on the homepage | Run semantic vector search backed by Qdrant + BAAI embeddings |
| View product details, ratings, tags, and images | Review Redis-backed session persistence with graceful fallback |
| Add items to your cart and adjust quantities | Examine demand forecasting and smart reorder logic |
| Checkout and receive an order number | Walk through the LangGraph intent-routing workflow |
| Track any order with a live timestamped milestone timeline | Swap LLM providers via a single env variable (OpenAI ↔ Anthropic) |
| Get AI recommendations based on purchase history | Spin up the entire stack with one `docker compose up` command |
| Ask the AI to compare products side-by-side | |
| Get EMI breakdowns and best-deal suggestions from the Pricing Agent | |
| Ask about return/refund policy via the Support Agent | |

---

## Architecture Overview

```mermaid
graph TD
    FE["🖥️ Next.js Frontend\\nChat · Products · Cart · Checkout · Orders"]
    BE["⚙️ FastAPI Backend"]
    LG["🔀 LangGraph Workflow\\nIntent Detection → Route"]
    SA["🛍️ Shopping Agent"]
    PA["💰 Pricing Agent"]
    SU["🎧 Support Agent"]
    IA["📦 Inventory Agent"]
    PG[("🐘 PostgreSQL\\nMain Database")]
    QD[("🔍 Qdrant\\nVector Database")]
    RD[("🟥 Redis\\nSession Store")]
    EM["🤖 BAAI/bge-small-en\\nEmbedding Model"]

    FE -->|HTTP| BE
    BE --> LG
    LG --> SA
    LG --> PA
    LG --> SU
    LG --> IA
    BE --> PG
    BE --> QD
    BE --> RD
    QD --> EM
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TailwindCSS, React |
| Backend | Python, FastAPI, async |
| AI Orchestration | LangGraph, LangChain |
| LLM | OpenAI GPT-4o-mini or Anthropic Claude |
| Embeddings | BAAI/bge-small-en-v1.5 (sentence-transformers) |
| Vector DB | Qdrant |
| Relational DB | PostgreSQL (SQLAlchemy async) |
| Session Store | Redis (with in-memory fallback) |
| Containerization | Docker, Docker Compose |

---

## Multi-Agent System

### 1. Shopping Agent
- Natural language product search via semantic embeddings
- Product comparison (side-by-side feature matrix)
- Cart operations (add, remove, view)
- **Purchase-history recommendations** – surfaces unowned products from familiar categories/brands
- **Frequently bought together** – co-purchase data from order history

### 2. Pricing Agent
- Price analysis and value scoring
- Best deal discovery
- EMI calculations
- Discount intelligence

### 3. Customer Support Agent
- Order tracking by order number or ID with **timestamped milestone timeline**
- Returns and refund policy guidance
- FAQ handling

### 4. Inventory Agent
- Stock level monitoring and low-stock alerts
- **Demand forecasting** – 30-day rolling average daily velocity with days-of-stock-remaining
- **Smart reorder suggestions** – demand-aware quantities sorted by urgency score

### Intent Router (LangGraph)

```mermaid
flowchart TD
    A["💬 User Message"] --> B["🧠 Intent Detection\nLLM Classifier"]
    B --> C{Route}
    C -->|shopping| D["🛍️ Shopping Agent"]
    C -->|pricing| E["💰 Pricing Agent"]
    C -->|support| F["🎧 Support Agent"]
    C -->|inventory| G["📦 Inventory Agent"]
    C -->|general| H["💡 General Response"]
    D --> Z["✅ Final Response"]
    E --> Z
    F --> Z
    G --> Z
    H --> Z
```

---

## Database Schema

```sql
users           – profiles, preferences (JSON), roles
categories      – hierarchical product categories
products        – name, price, features (JSON), specs (JSON), tags (JSON)
inventory       – per-product stock, reserved qty, reorder thresholds
cart            – one cart per user
cart_items      – product + quantity
orders          – order number, status, total, shipping
order_items     – line items
reviews         – ratings, titles, bodies
```

---

## Folder Structure

```
e-commerce/
├── backend/
│   ├── agents/
│   │   ├── base.py                  # AgentBase + LLM factory
│   │   ├── shopping_agent.py        # Main shopping AI
│   │   ├── pricing_agent.py         # Pricing intelligence
│   │   ├── support_agent.py         # Customer support
│   │   └── inventory_agent.py       # Stock management + forecasting
│   ├── tools/
│   │   ├── vector_search.py         # Qdrant + embeddings
│   │   ├── product_search_tool.py   # Search + compare tools
│   │   ├── cart_tools.py            # Cart management tools
│   │   ├── order_tools.py           # Checkout + timestamped tracking
│   │   ├── recommendation_tool.py   # Purchase-history & co-purchase recs
│   │   └── demand_forecast.py       # Demand velocity + smart reorder
│   ├── services/
│   │   └── session_store.py         # Redis-backed session persistence
│   ├── workflows/
│   │   └── shopping_graph.py        # LangGraph multi-agent graph
│   ├── database/
│   │   ├── models.py                # SQLAlchemy ORM models
│   │   ├── database.py              # Async engine + sessions
│   │   └── seed_products.py         # Sample data + Qdrant indexing
│   ├── api/
│   │   └── routes.py                # All FastAPI endpoints
│   ├── config.py                    # Pydantic settings
│   ├── main.py                      # App entry point
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/
│       │   ├── page.tsx             # Home (chat + product grid)
│       │   ├── cart/page.tsx        # Shopping cart
│       │   ├── checkout/page.tsx    # Checkout flow
│       │   └── orders/page.tsx      # Order tracking
│       ├── components/
│       │   ├── ChatInterface.tsx    # AI chat UI
│       │   ├── ProductCard.tsx      # Product display
│       │   └── Navbar.tsx           # Navigation
│       └── lib/api.ts               # Typed API client
├── docker-compose.yml
├── setup.sh
└── .env.example
```

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker Desktop

### Step 1 – Clone and Configure

```bash
cd /path/to/e-commerce
cp .env.example .env
```

Edit `.env` and set your API key:
```
# For OpenAI:
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...

# OR for Anthropic Claude:
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-6

# Optional – Redis for persistent chat sessions (falls back to in-memory if omitted):
REDIS_URL=redis://localhost:6379/0
```

### Step 2 – Start Infrastructure (PostgreSQL + Qdrant + Redis)

```bash
docker compose up -d postgres qdrant redis
```

> Redis is optional. If it is not running, conversation history is kept in-memory for the lifetime of the backend process.

### Step 3 – Backend Setup

```bash
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### Step 4 – Seed Database

```bash
# From project root (with venv activated):
python -m backend.database.seed_products
```

This will:
- Create all PostgreSQL tables
- Insert 13+ sample products across 8 categories (Laptops, Smartphones, Audio, Keyboards, Monitors, Mice, Tablets, Cameras)
- Create two demo accounts (see below)
- Download BAAI/bge-small-en-v1.5 embedding model (~130MB, one-time)
- Index all products in Qdrant for semantic search

**Demo accounts** (created by the seed script):

| Email | Password | Role |
|-------|----------|------|
| `demo@example.com` | `demo1234` | User |
| `admin@example.com` | `admin1234` | Admin |

### Step 5 – Start Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: http://localhost:8000/docs

### Step 6 – Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:3000

---

## Docker Compose (All-in-one)

```bash
# Set your API key in .env first
docker compose up --build
```

Spins up: PostgreSQL + Qdrant + Redis + FastAPI + Next.js

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | AI agent chat |
| DELETE | `/api/chat/{session_id}` | Clear conversation history |
| GET | `/api/products` | List/search products |
| GET | `/api/products/{id}` | Product details |
| GET | `/api/products/{id}/bought-together` | Frequently bought together |
| GET | `/api/recommendations` | Personalised recommendations |
| GET | `/api/cart` | View cart |
| POST | `/api/cart/add` | Add to cart |
| DELETE | `/api/cart/{id}` | Remove from cart |
| POST | `/api/checkout` | Place order |
| GET | `/api/orders` | List orders |
| GET | `/api/orders/{id}` | Track order (timestamped timeline) |
| GET | `/api/health` | Health check |

---

## Example AI Interactions

```
User: "Find the best gaming laptop under ₹1,00,000 with RTX GPU"
→ Shopping Agent → search_products(query=..., max_price=100000)
→ Returns: ASUS ROG Strix G15 (RTX 4060, ₹89,999)

User: "What should I buy based on my past orders?"
→ Shopping Agent → get_purchase_history_recommendations(user_id=1)
→ Returns: top-rated products from categories/brands the user has bought before

User: "What else do people buy with the ASUS ROG?"
→ Shopping Agent → get_frequently_bought_together(product_id=1)
→ Returns: co-purchased products ranked by frequency

User: "Where is my order ORD-2024-XYZ123?"
→ Support Agent → track_order("ORD-2024-XYZ123", user_id=1)
→ Returns: timestamped milestone timeline (placed → confirmed → packed → shipped → delivered)

User: "Which products are running low and need restocking?"
→ Inventory Agent → get_smart_reorder_suggestions()
→ Returns: urgency-ranked list with demand velocity and days of stock remaining

User: "How long will stock of product 7 last at current sales rate?"
→ Inventory Agent → forecast_demand(product_id=7)
→ Returns: avg daily velocity, days remaining, risk level, suggested reorder qty

User: "What's the best deal today?"
→ Pricing Agent → find_best_deals(min_discount=15)
→ Returns: products sorted by discount %
```

---

## Sample Products Included

| Product | Price | Discount |
|---------|-------|----------|
| ASUS ROG Strix G15 (RTX 4060) | ₹89,999 | 10% |
| Lenovo IdeaPad Gaming 3 (RTX 3050) | ₹54,999 | 15% |
| MSI Titan GT77 (RTX 4090) | ₹2,99,999 | 9% |
| Apple MacBook Air M3 | ₹1,14,900 | 4% |
| HP Pavilion 15 | ₹54,999 | 8% |
| Keychron K2 Pro Wireless | ₹8,499 | 15% |
| Royal Kludge RK84 | ₹3,999 | 27% |
| Sony WH-1000XM5 | ₹24,999 | 17% |
| Samsung Galaxy S24 Ultra | ₹1,29,999 | 4% |
| OnePlus 12 5G | ₹64,999 | 7% |
| LG UltraGear 27" 165Hz | ₹29,999 | 14% |
| boAt Rockerz 550 | ₹1,499 | 50% |
| Corsair K70 RGB | ₹11,999 | 20% |

---

## Advanced Features

- **Recommendations UI**: A "Top picks for you" / "You might like" horizontal scroll row is shown on the homepage below the product grid, powered by `GET /api/recommendations`
- **Purchase-history recommendations**: Surfaces products from categories/brands a user has previously bought; falls back to top-rated for new users
- **Frequently bought together**: Co-purchase analysis from `order_items` — "customers also bought"
- **Demand forecasting**: 30-day rolling daily velocity per product, days-of-stock-remaining projection, and risk classification (CRITICAL / HIGH / MEDIUM / LOW)
- **Smart reorder suggestions**: Demand-aware reorder quantities sorted by urgency score, replacing the simple threshold-only approach
- **Persistent sessions**: Conversation history stored in Redis (24-hour TTL, 20-turn window) with transparent in-memory fallback (capped at 500 sessions) when Redis is unavailable
- **Timestamped order tracking**: Each tracking milestone (placed → confirmed → packed → shipped → delivered) carries a derived timestamp and completed flag; the UI renders each step with its timestamp and colour-codes pending vs completed milestones
- **Multi-agent routing**: LangGraph routes each query to the most capable agent
- **Semantic search**: BAAI/bge-small-en-v1.5 embeddings with Qdrant cosine similarity
- **Price filtering**: Vector search filters combined with metadata (min/max price, brand)
- **Real-time cart count**: Navbar auto-refreshes every 5 seconds
- **Markdown rendering**: AI responses render rich markdown with lists, bold, etc.
- **Intent visualization**: Each AI response shows which agent handled it and which tools were called

---

## Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `LLM_MODEL` | `gpt-4o-mini` | OpenAI model name |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-6` | Anthropic model name |
| `EMBEDDING_MODEL` | `BAAI/bge-small-en-v1.5` | HuggingFace model |
| `DATABASE_URL` | `postgresql://...` | Postgres connection string |
| `QDRANT_HOST` | `localhost` | Qdrant host |
| `QDRANT_PORT` | `6333` | Qdrant port |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string (optional) |
