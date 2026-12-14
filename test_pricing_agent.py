
import asyncio
import time

from backend.agents.pricing_agent import create_pricing_agent
from langchain_core.messages import HumanMessage


async def main():
    print("1. Creating pricing agent...", flush=True)
    start = time.perf_counter()

    agent = create_pricing_agent()

    print(
        f"2. Agent created in {time.perf_counter() - start:.2f}s",
        flush=True
    )

    print("3. Calling pricing agent...", flush=True)
    llm_start = time.perf_counter()

    try:
        result = await asyncio.wait_for(
            agent.invoke([
                HumanMessage(
                    content="Find the best available deals with at least 10% discount."
                )
            ]),
            timeout=90
        )

        print(
            f"4. Completed in {time.perf_counter() - llm_start:.2f}s",
            flush=True
        )
        print("5. Response:", result["response"], flush=True)
        print("6. Tool calls:", result["tool_calls"], flush=True)

    except asyncio.TimeoutError:
        print("ERROR: Timed out after 90 seconds.", flush=True)

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
