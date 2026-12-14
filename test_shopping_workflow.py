
import asyncio
import time
import faulthandler

from backend.workflows.shopping_graph import run_shopping_workflow

# Print Python stack traces every 15 seconds
faulthandler.dump_traceback_later(15, repeat=True)

async def main():
    start = time.perf_counter()

    print("Starting Shopping Workflow...", flush=True)

    try:
        result = await asyncio.wait_for(
            run_shopping_workflow(
                user_message="Find mobile phones priced at ₹5,000.",
                conversation_history=[],
                user_context={}
            ),
            timeout=65
        )

        print("\nWORKFLOW SUCCESS", flush=True)
        print("Intent:", result["intent"], flush=True)
        print("Response:", result["response"], flush=True)
        print("Tool calls:", result["tool_calls"], flush=True)

    except asyncio.TimeoutError:
        print("\nWORKFLOW TIMEOUT", flush=True)

    except Exception as e:
        print("\nWORKFLOW ERROR:", repr(e), flush=True)

    finally:
        faulthandler.cancel_dump_traceback_later()
        print(
            f"Total time: {time.perf_counter() - start:.2f}s",
            flush=True
        )

if __name__ == "__main__":
    asyncio.run(main())
