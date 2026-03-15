"""
Central configuration for the Agentic E-commerce Platform.
Reads from environment variables with sensible defaults for local development.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Application ───────────────────────────────────────────────────────────
    APP_NAME: str = "Agentic E-commerce Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-secret-key-change-in-production"

    # ── Database (PostgreSQL) ─────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/ecommerce_db"

    # ── Qdrant (Vector DB) ────────────────────────────────────────────────────
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "products"

    # ── Embeddings ────────────────────────────────────────────────────────────
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    EMBEDDING_DIMENSION: int = 384

    # ── LLM ──────────────────────────────────────────────────────────────────
    # Set OPENAI_API_KEY or ANTHROPIC_API_KEY in your environment.
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    # Which provider to use: "openai" | "anthropic"
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4o-mini"          # used when provider == openai
    ANTHROPIC_MODEL: str = "claude-sonnet-4-6"  # used when provider == anthropic

    # ── Redis (optional – session persistence) ────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # ── Search defaults ───────────────────────────────────────────────────────
    DEFAULT_SEARCH_LIMIT: int = 10
    DEFAULT_SEARCH_SCORE_THRESHOLD: float = 0.3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
