"""
FastAPI application entry point for the Agentic E-commerce Platform.

Startup sequence:
  1. Initialize PostgreSQL tables
  2. Connect to Qdrant and load embedding model
  3. Register all API routes
  4. Configure CORS for the Next.js frontend
"""

import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.auth_routes import auth_router
from backend.api.routes import router
from backend.config import settings
from backend.database.database import init_db
from backend.tools.vector_search import get_vector_service

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage startup and shutdown events."""
    logger.info("🚀 Starting Agentic E-commerce Platform...")

    # Initialize DB schema
    logger.info("📦 Initializing database tables...")
    await init_db()

    # Warm up vector search (loads embedding model once)
    logger.info("🔍 Loading embedding model and connecting to Qdrant...")
    await get_vector_service()

    logger.info("✅ Platform ready!")
    yield
    logger.info("👋 Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Agentic AI E-commerce Platform with multi-agent RAG system",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ─────────────────────────────────────────────────────────────────────
app.include_router(router, prefix="/api")
app.include_router(auth_router, prefix="/api")


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health",
    }
