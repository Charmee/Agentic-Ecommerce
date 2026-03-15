"""
Vector search service using Qdrant + BAAI/bge-small-en-v1.5 embeddings.

Provides semantic product search so users can query in natural language:
  "gaming laptop under 80000 with RTX GPU good battery life"
"""

from __future__ import annotations

import asyncio
from typing import Any
from uuid import uuid4

from sentence_transformers import SentenceTransformer
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    Range,
    SearchRequest,
    VectorParams,
)

from backend.config import settings


class VectorSearchService:
    """Singleton-style service for embedding and Qdrant operations."""

    _instance: "VectorSearchService | None" = None
    _initialized: bool = False

    def __new__(cls) -> "VectorSearchService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._model: SentenceTransformer | None = None
        self._client: AsyncQdrantClient | None = None

    async def initialize(self) -> None:
        """Load embedding model and connect to Qdrant (idempotent)."""
        if self._initialized:
            return

        # Load sentence-transformer model (downloads once, cached locally)
        loop = asyncio.get_event_loop()
        self._model = await loop.run_in_executor(
            None, lambda: SentenceTransformer(settings.EMBEDDING_MODEL)
        )

        self._client = AsyncQdrantClient(
            host=settings.QDRANT_HOST, port=settings.QDRANT_PORT
        )

        # Ensure collection exists
        existing = await self._client.get_collections()
        existing_names = [c.name for c in existing.collections]

        if settings.QDRANT_COLLECTION not in existing_names:
            await self._client.create_collection(
                collection_name=settings.QDRANT_COLLECTION,
                vectors_config=VectorParams(
                    size=settings.EMBEDDING_DIMENSION,
                    distance=Distance.COSINE,
                ),
            )

        VectorSearchService._initialized = True

    async def embed(self, text: str) -> list[float]:
        """Return embedding vector for a single text string."""
        loop = asyncio.get_event_loop()
        vector = await loop.run_in_executor(
            None, lambda: self._model.encode(text, normalize_embeddings=True).tolist()
        )
        return vector

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return embedding vectors for a list of texts."""
        loop = asyncio.get_event_loop()
        vectors = await loop.run_in_executor(
            None,
            lambda: self._model.encode(
                texts, normalize_embeddings=True, batch_size=32
            ).tolist(),
        )
        return vectors

    async def upsert_documents(self, docs: list[dict[str, Any]]) -> None:
        """
        Upsert documents into Qdrant.

        Each doc must have:
          id      – unique string ID
          text    – text to embed
          payload – arbitrary dict stored alongside the vector
        """
        texts = [d["text"] for d in docs]
        vectors = await self.embed_batch(texts)

        points = [
            PointStruct(
                id=str(uuid4()),
                vector=vec,
                payload={"doc_id": doc["id"], **doc["payload"]},
            )
            for doc, vec in zip(docs, vectors)
        ]

        await self._client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=points,
        )

    async def search(
        self,
        query: str,
        limit: int = 10,
        score_threshold: float = 0.3,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Semantic search over the products collection.

        filters can contain:
          max_price    – float upper bound on price
          min_price    – float lower bound on price
          brand        – exact brand string match
          tags         – list of tag strings (any match)
        """
        query_vector = await self.embed(query)

        qdrant_filter = self._build_filter(filters or {})

        results = await self._client.search(
            collection_name=settings.QDRANT_COLLECTION,
            query_vector=query_vector,
            limit=limit,
            score_threshold=score_threshold,
            query_filter=qdrant_filter,
            with_payload=True,
        )

        return [
            {
                "score": r.score,
                "product_id": r.payload.get("product_id"),
                "name": r.payload.get("name"),
                "price": r.payload.get("price"),
                "brand": r.payload.get("brand"),
                "rating": r.payload.get("rating"),
                "discount_percent": r.payload.get("discount_percent"),
                "tags": r.payload.get("tags", []),
            }
            for r in results
        ]

    def _build_filter(self, filters: dict[str, Any]) -> Filter | None:
        conditions = []

        if "max_price" in filters and filters["max_price"] is not None:
            conditions.append(
                FieldCondition(
                    key="price",
                    range=Range(lte=float(filters["max_price"])),
                )
            )

        if "min_price" in filters and filters["min_price"] is not None:
            conditions.append(
                FieldCondition(
                    key="price",
                    range=Range(gte=float(filters["min_price"])),
                )
            )

        if "brand" in filters and filters["brand"]:
            conditions.append(
                FieldCondition(
                    key="brand",
                    match=MatchValue(value=filters["brand"]),
                )
            )

        if not conditions:
            return None

        return Filter(must=conditions)


# Module-level singleton
_vector_service: VectorSearchService | None = None


async def get_vector_service() -> VectorSearchService:
    global _vector_service
    if _vector_service is None:
        _vector_service = VectorSearchService()
        await _vector_service.initialize()
    return _vector_service
