
import asyncio
import time

from langchain_ollama import ChatOllama
from backend.config import settings


async def main():
    llm = ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0,
        num_predict=128,
    )

    print("Testing direct Ollama response...", flush=True)

    start = time.perf_counter()

    try:
        response = await asyncio.wait_for(
            llm.ainvoke(
                "Explain in two short sentences what a good mobile phone is."
            ),
            timeout=60,
        )

        elapsed = time.perf_counter() - start

        print(f"Response time: {elapsed:.2f} seconds")
        print("Response:", response.content)

    except asyncio.TimeoutError:
        print("Ollama timed out after 60 seconds.")

    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")


if __name__ == "__main__":
    asyncio.run(main())
