# Agentic AI E-commerce Platform

A production-quality, portfolio-level AI e-commerce platform featuring **multi-agent systems**, **RAG/semantic search**, **LangGraph workflows**, and a modern Next.js chat interface.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Next.js Frontend                         │
│   Chat Interface │ Product Grid │ Cart │ Checkout │ Orders  │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                            │
│                                                              │
│  ┌─────────────── LangGraph Workflow ──────────────────┐    │
│  │                                                      │    │
│  │  START → Intent Detection → Route                    │    │
│  │                              ├─ Shopping Agent       │    │
│  │                              ├─ Pricing Agent        │    │
│  │                              ├─ Support Agent        │    │
│  │                              └─ Inventory Agent      │    │
│  │                                      ↓               │    │
│  │                                    END               │    │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Tools: search_products │ compare │ cart │ checkout │ track  │
└────────────┬──────────────────────────┬─────────────────────┘
             │                          │
    ┌────────▼──────┐          ┌────────▼──────┐
    │  PostgreSQL   │          │    Qdrant      │
    │  (main DB)    │          │  (vector DB)   │
    └───────────────┘          └───────────────┘
             │
    ┌────────▼──────────────┐
    │  BAAI/bge-small-en    │
    │  (embedding model)    │
    └───────────────────────┘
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
| Containerization | Docker, Docker Compose |

---

## Multi-Agent System

### 1. Shopping Agent
- Natural language product search via semantic embeddings
- Product comparison (side-by-side feature matrix)
- Cart operations (add, remove, view)
- Personalized recommendations

### 2. Pricing Agent
- Price analysis and value scoring
- Best deal discovery
- EMI calculations
- Discount intelligence

### 3. Customer Support Agent
- Order tracking by order number or ID
- Returns and refund policy guidance
- FAQ handling

### 4. Inventory Agent
- Stock level monitoring
- Low-stock alerts
- Restock suggestions

### Intent Router (LangGraph)
```
User Message → Intent Detection (LLM classifier)
                      ↓
              shopping | pricing | support | inventory | general
                      ↓
              Specialized Agent (with tools)
                      ↓
              Final Response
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
│   │   ├── base.py              # AgentBase + LLM factory
│   │   ├── shopping_agent.py    # Main shopping AI
│   │   ├── pricing_agent.py     # Pricing intelligence
│   │   ├── support_agent.py     # Customer support
│   │   └── inventory_agent.py  # Stock management
│   ├── tools/
│   │   ├── vector_search.py     # Qdrant + embeddings
│   │   ├── product_search_tool.py  # Search + compare tools
│   │   ├── cart_tools.py        # Cart management tools
│   │   └── order_tools.py       # Checkout + tracking tools
│   ├── workflows/
│   │   └── shopping_graph.py    # LangGraph multi-agent graph
│   ├── database/
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── database.py          # Async engine + sessions
│   │   └── seed_products.py     # Sample data + Qdrant indexing
│   ├── api/
│   │   └── routes.py            # All FastAPI endpoints
│   ├── config.py                # Pydantic settings
│   ├── main.py                  # App entry point
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/
│       │   ├── page.tsx         # Home (chat + product grid)
│       │   ├── cart/page.tsx    # Shopping cart
│       │   ├── checkout/page.tsx # Checkout flow
│       │   └── orders/page.tsx  # Order tracking
│       ├── components/
│       │   ├── ChatInterface.tsx  # AI chat UI
│       │   ├── ProductCard.tsx    # Product display
│       │   └── Navbar.tsx        # Navigation
│       └── lib/api.ts           # Typed API client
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
```

### Step 2 – Start Infrastructure (PostgreSQL + Qdrant)

```bash
docker compose up -d postgres qdrant
```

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
- Insert 13+ sample products across 5 categories
- Download BAAI/bge-small-en-v1.5 embedding model (~130MB, one-time)
- Index all products in Qdrant for semantic search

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

Spins up: PostgreSQL + Qdrant + FastAPI + Next.js

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | AI agent chat |
| GET | `/api/products` | List/search products |
| GET | `/api/products/{id}` | Product details |
| GET | `/api/cart` | View cart |
| POST | `/api/cart/add` | Add to cart |
| DELETE | `/api/cart/{id}` | Remove from cart |
| POST | `/api/checkout` | Place order |
| GET | `/api/orders` | List orders |
| GET | `/api/orders/{id}` | Track order |
| GET | `/api/health` | Health check |

---

## Example AI Interactions

```
User: "Find the best gaming laptop under ₹1,00,000 with RTX GPU"
→ Shopping Agent → search_products(query=..., max_price=100000)
→ Returns: ASUS ROG Strix G15 (RTX 4060, ₹89,999)

User: "Compare the ASUS ROG and Lenovo IdeaPad"
→ Shopping Agent → compare_products([1, 2])
→ Returns: feature matrix with GPU, RAM, price comparison

User: "Add the ASUS one to my cart"
→ Shopping Agent → add_to_cart(product_id=1, user_id=1)
→ Returns: "✅ 'ASUS ROG Strix G15' added to your cart."

User: "Where is my order ORD-2024-XYZ123?"
→ Support Agent → track_order("ORD-2024-XYZ123", user_id=1)
→ Returns: status, timeline, estimated delivery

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

- **Memory system**: User preferences stored in JSON column, passed to agents for personalization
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
