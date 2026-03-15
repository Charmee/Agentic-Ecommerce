"""
Persistent session store for conversation history.

Tries Redis first; falls back to an in-process dict so the app works
without Redis during development.

Redis key schema:  chat_session:<session_id>
Value format:      JSON-serialised list of {role, content} dicts
TTL:               24 hours per session
"""

from __future__ import annotations

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

logger = logging.getLogger(__name__)

# ── Fallback in-memory store ───────────────────────────────────────────────────
_memory_store: dict[str, list[dict]] = {}

# ── Redis connection (lazy) ────────────────────────────────────────────────────
_redis_client = None
_redis_available = False

_SESSION_TTL = 86_400  # 24 h in seconds
_MAX_MEMORY_SESSIONS = 500
_KEY_PREFIX = "chat_session:"
_MAX_MESSAGES = 40  # keep last 20 turns (40 messages)


def _get_redis():
    """Return a Redis client, or None if Redis is unavailable."""
    global _redis_client, _redis_available

    if _redis_client is not None:
        return _redis_client if _redis_available else None

    try:
        import redis.asyncio as aioredis
        from backend.config import settings

        redis_url = getattr(settings, "REDIS_URL", "redis://localhost:6379/0")
        _redis_client = aioredis.from_url(redis_url, decode_responses=True)
        _redis_available = True
        logger.info("Session store: Redis connected at %s", redis_url)
    except Exception as exc:
        logger.warning("Session store: Redis unavailable (%s) – using in-memory fallback", exc)
        _redis_available = False

    return _redis_client if _redis_available else None


# ── Serialisation helpers ──────────────────────────────────────────────────────

def _serialise(messages: list[BaseMessage]) -> list[dict]:
    out = []
    for m in messages:
        if isinstance(m, HumanMessage):
            out.append({"role": "human", "content": m.content})
        elif isinstance(m, AIMessage):
            out.append({"role": "ai", "content": m.content})
    return out


def _deserialise(data: list[dict]) -> list[BaseMessage]:
    msgs: list[BaseMessage] = []
    for d in data:
        role = d.get("role")
        content = d.get("content", "")
        if role == "human":
            msgs.append(HumanMessage(content=content))
        elif role == "ai":
            msgs.append(AIMessage(content=content))
    return msgs


# ── Public API ─────────────────────────────────────────────────────────────────

async def get_session(session_id: str) -> list[BaseMessage]:
    """Load conversation history for a session."""
    key = _KEY_PREFIX + session_id
    r = _get_redis()

    if r is not None:
        try:
            raw = await r.get(key)
            if raw:
                return _deserialise(json.loads(raw))
            return []
        except Exception as exc:
            logger.warning("Redis get failed (%s) – falling back to memory", exc)

    # In-memory fallback
    return _deserialise(_memory_store.get(key, []))


async def save_session(session_id: str, messages: list[BaseMessage]) -> None:
    """Persist conversation history, keeping the last _MAX_MESSAGES messages."""
    trimmed = messages[-_MAX_MESSAGES:]
    serialised = _serialise(trimmed)
    key = _KEY_PREFIX + session_id
    r = _get_redis()

    if r is not None:
        try:
            await r.set(key, json.dumps(serialised), ex=_SESSION_TTL)
            return
        except Exception as exc:
            logger.warning("Redis set failed (%s) – falling back to memory", exc)

    # In-memory fallback – cap at _MAX_MEMORY_SESSIONS to avoid unbounded growth
    if key not in _memory_store and len(_memory_store) >= _MAX_MEMORY_SESSIONS:
        oldest = next(iter(_memory_store))
        del _memory_store[oldest]
    _memory_store[key] = serialised


async def delete_session(session_id: str) -> None:
    """Remove a session (e.g. on explicit logout or reset)."""
    key = _KEY_PREFIX + session_id
    r = _get_redis()

    if r is not None:
        try:
            await r.delete(key)
            return
        except Exception:
            pass

    _memory_store.pop(key, None)
