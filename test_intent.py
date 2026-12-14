
import asyncio
import time

from langchain_core.messages import HumanMessage
from backend.workflows.shopping_graph import intent_detection

async def main():
    state = {
        "messages": [
            HumanMessage(
                content="Find mobile phones priced at ₹5,000."
            )
        ],
        "intent": "",
        "user_context": {},
        "tool_calls": [],
        "final_response": "",
    }

    start = time.perf_counter()

    print("Testing intent detection...", flush=True)

    try:
        result = await asyncio.wait_for(
            intent_detection(state),
            timeout=40
        )

        print("Detected intent:", result["intent"], flush=True)

    except Exception as e:
        print("ERROR:", repr(e), flush=True)

    print(
        f"Execution time: {time.perf_counter() - start:.2f}s",
        flush=True
    )

if __name__ == "__main__":
    asyncio.run(main())
