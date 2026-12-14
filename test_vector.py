
import asyncio
import time

from backend.tools.vector_search import get_vector_service


async def main():
    start = time.perf_counter()

    print("1. Initializing vector service...", flush=True)
    service = await asyncio.wait_for(
        get_vector_service(),
        timeout=120
    )
    print(
        f"Initialization: {time.perf_counter() - start:.2f}s",
        flush=True
    )

    search_start = time.perf_counter()
    print("2. Testing semantic search...", flush=True)

    results = await asyncio.wait_for(
        service.search("mobile phones under 5000", limit=5),
        timeout=45
    )

    print(
        f"Search: {time.perf_counter() - search_start:.2f}s",
        flush=True
    )
    print(f"Results found: {len(results)}", flush=True)
    print(results[:2], flush=True)


if __name__ == "__main__":
    asyncio.run(main())
