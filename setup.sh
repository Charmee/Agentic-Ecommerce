#!/usr/bin/env bash
# setup.sh – one-shot local dev setup for Agentic E-commerce Platform
set -e

echo "======================================================"
echo "  Agentic E-commerce Platform – Local Setup"
echo "======================================================"

# ── Check dependencies ─────────────────────────────────────────────────────────
command -v python3 >/dev/null 2>&1 || { echo "❌  Python 3.11+ required"; exit 1; }
command -v node >/dev/null 2>&1    || { echo "❌  Node 18+ required"; exit 1; }
command -v docker >/dev/null 2>&1  || { echo "❌  Docker required for Postgres + Qdrant"; exit 1; }

# ── .env file ──────────────────────────────────────────────────────────────────
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "📝  Created .env from .env.example – edit it and add your API key!"
fi

# ── Start infrastructure ───────────────────────────────────────────────────────
echo ""
echo "🐳  Starting PostgreSQL and Qdrant via Docker Compose..."
docker compose up -d postgres qdrant
echo "   Waiting for services..."
sleep 8

# ── Python backend ─────────────────────────────────────────────────────────────
echo ""
echo "🐍  Setting up Python virtual environment..."
cd backend

python3 -m venv .venv
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo ""
echo "🌱  Seeding database and indexing products..."
cd ..
python -m backend.database.seed_products

# ── Node frontend ──────────────────────────────────────────────────────────────
echo ""
echo "📦  Installing frontend dependencies..."
cd frontend
npm install --silent
cd ..

echo ""
echo "======================================================"
echo "  ✅  Setup complete!"
echo ""
echo "  Start backend:   cd backend && source .venv/bin/activate && uvicorn backend.main:app --reload"
echo "  Start frontend:  cd frontend && npm run dev"
echo ""
echo "  Backend API:  http://localhost:8000/docs"
echo "  Frontend:     http://localhost:3000"
echo "======================================================"
